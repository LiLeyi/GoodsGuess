import random
import re
from urllib.parse import quote

import requests


class KeywordMixin:
    def get_taobao_suggestions(self, query, area="c2c"):
        params = {
            "code": "utf-8",
            "q": query,
            "area": area,
        }
        if area != "shade_recommand":
            params["k"] = "1"

        response = requests.get(
            "https://suggest.taobao.com/sug",
            params=params,
            headers=self.headers,
            timeout=20,
        )
        response.raise_for_status()
        return response.json()

    def clean_keyword(self, keyword):
        cleaned = re.sub(r"\s+", "", str(keyword or "")).strip(" ,./\\|+-_()[]{}")
        if not cleaned:
            return ""
        if len(cleaned) < 2 or len(cleaned) > 14:
            return ""
        return cleaned

    def build_taobao_search_url(self, keyword):
        return f"https://s.taobao.com/search?q={quote(keyword)}"

    def is_noisy_keyword(self, category, keyword):
        if any(noise in keyword for noise in self.generic_noise_words):
            return True
        if any(
            noise in keyword
            for noise in self.category_noise_keywords.get(category, set())
        ):
            return True
        return False

    def is_related_keyword(self, category, keyword):
        related_terms = [category] + self.category_seed_keywords.get(category, [])
        return any(
            len(term) >= 2 and (term in keyword or keyword in term)
            for term in related_terms
        )

    def extract_category_keywords(self, category):
        keywords = set(self.category_seed_keywords.get(category, [category]))
        if category not in self.literal_category_match_blacklist:
            keywords.add(category)
        suggestion_phrases = set()

        for area in ("c2c", "ssrch", "shade_recommand"):
            try:
                data = self.get_taobao_suggestions(category, area=area)
            except Exception:
                continue

            if isinstance(data.get("result"), list):
                for item in data["result"][:10]:
                    if isinstance(item, list) and item:
                        suggestion_phrases.add(str(item[0]))
                    elif isinstance(item, str):
                        suggestion_phrases.add(item)
            elif isinstance(data.get("result"), dict):
                for key in ("show", "search"):
                    value = data["result"].get(key)
                    if value:
                        suggestion_phrases.add(str(value))

            for magic in data.get("magic", [])[:3]:
                for group in magic.get("data", []):
                    for item in group:
                        title = item.get("title")
                        if title:
                            suggestion_phrases.add(title)

        cleaned_keywords = set()
        for keyword in keywords:
            cleaned = self.clean_keyword(keyword)
            if not cleaned or self.is_noisy_keyword(category, cleaned):
                continue
            cleaned_keywords.add(cleaned)

        for phrase in suggestion_phrases:
            cleaned = self.clean_keyword(phrase)
            if not cleaned:
                continue
            if self.is_noisy_keyword(category, cleaned):
                continue
            if not self.is_related_keyword(category, cleaned):
                continue
            cleaned_keywords.add(cleaned)

            for seed in self.category_seed_keywords.get(category, []):
                if len(seed) >= 2 and seed in cleaned:
                    cleaned_keywords.add(seed)

        return sorted(cleaned_keywords, key=lambda item: (-len(item), item))

    def extract_search_terms(self, keyword):
        terms = set()
        cleaned = self.clean_keyword(keyword)
        if not cleaned:
            return []

        terms.add(cleaned)
        for token in re.findall(r"[\u4e00-\u9fff]{2,8}", cleaned):
            token = self.clean_keyword(token)
            if not token or token in self.generic_noise_words:
                continue
            terms.add(token)

        for seed_terms in self.category_seed_keywords.values():
            for seed in seed_terms:
                if len(seed) >= 2 and seed in cleaned:
                    terms.add(seed)

        return sorted(terms, key=lambda item: (-len(item), item))

    def load_random_word_pool(self):
        if self._random_word_pool is not None:
            return self._random_word_pool

        pool = []
        seen = set()

        try:
            from pathlib import Path

            import jieba  # type: ignore

            dict_path = Path(jieba.__file__).resolve().parent / "dict.txt"
            with dict_path.open("r", encoding="utf-8") as f:
                for line in f:
                    parts = line.strip().split()
                    if len(parts) < 2:
                        continue
                    word = self.clean_keyword(parts[0])
                    if not word:
                        continue
                    try:
                        freq = int(parts[1])
                    except Exception:
                        continue
                    tag = parts[2] if len(parts) >= 3 else ""
                    if freq < 500:
                        continue
                    if tag in {"nr", "ns", "nt", "nrt", "nrfg", "r", "m", "mq", "q"}:
                        continue
                    if tag and not (
                        tag.startswith("n")
                        or tag.startswith("vn")
                        or tag in {"a", "j", "l"}
                    ):
                        continue
                    if not re.fullmatch(r"[\u4e00-\u9fff]{2,5}", word):
                        continue
                    if word in seen:
                        continue
                    seen.add(word)
                    pool.append(word)
        except Exception:
            pass

        if len(pool) < 1000:
            try:
                import json
                from pathlib import Path

                import chinese_characters_words as ccw  # type: ignore

                data_dir = Path(ccw.__file__).resolve().parent / "鏁版嵁"
                idiom_path = next(data_dir.glob("*璇?json"), None)
                if idiom_path is not None:
                    idioms = json.loads(idiom_path.read_text(encoding="utf-8"))
                    for item in idioms:
                        word = self.clean_keyword(item.get("word", ""))
                        if not word:
                            continue
                        if not re.fullmatch(r"[\u4e00-\u9fff]{2,6}", word):
                            continue
                        if word in seen:
                            continue
                        seen.add(word)
                        pool.append(word)
            except Exception:
                pass

        self._random_word_pool = pool
        return self._random_word_pool

    def generate_random_search_keywords(self, keyword_count=5):
        word_pool = self.load_random_word_pool()
        if len(word_pool) >= keyword_count:
            return random.sample(word_pool, k=keyword_count)

        seed_pool = set(self.homepage_categories)
        for keywords in self.category_seed_keywords.values():
            seed_pool.update(keyword for keyword in keywords if len(keyword) >= 2)

        fallback_keywords = []
        for seed in seed_pool:
            cleaned = self.clean_keyword(seed)
            if cleaned and cleaned not in fallback_keywords:
                fallback_keywords.append(cleaned)
            if len(fallback_keywords) >= keyword_count:
                break

        return fallback_keywords[:keyword_count]
