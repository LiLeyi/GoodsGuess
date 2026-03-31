import concurrent.futures
import json
import random
import time


class GoodsMixin:
    def normalize_price(self, goods):
        if isinstance(goods.get("goodsprice"), (int, float)):
            return f"{goods['goodsprice'] / 100:.2f}"
        if goods.get("promoteprice") not in (None, ""):
            try:
                return f"{float(goods['promoteprice']):.2f}"
            except (TypeError, ValueError):
                return str(goods["promoteprice"])
        return "Unknown"

    def normalize_good(self, goods, page_no):
        title = goods.get("title")
        if not title:
            return None

        resource_id = goods.get("resourceid") or goods.get("feedid") or title
        return {
            "id": str(resource_id),
            "title": title,
            "price": self.normalize_price(goods),
            "page_no": page_no,
            "is_ad": bool(goods.get("ad", False)),
            "item_url": goods.get("eurl") or goods.get("tfs") or "",
            "image_url": goods.get("tbgoodslink") or "",
        }

    def score_good_for_category(self, good, category, keywords):
        title = good["title"]
        score = 0
        matched_terms = set()
        seed_keywords = self.category_seed_keywords.get(category, [])
        seed_hits = 0
        specific_seed_hits = 0
        generic_seeds = self.category_generic_seeds.get(category, set())
        positive_marker_hit = any(
            marker in title
            for marker in self.category_positive_markers.get(category, set())
        )
        negative_marker_hit = any(
            marker in title
            for marker in self.category_negative_markers.get(category, set())
        )
        literal_hit = False

        if category not in self.literal_category_match_blacklist and category in title:
            score += 8
            matched_terms.add(category)
            literal_hit = True

        if positive_marker_hit:
            score += 8

        for seed in seed_keywords:
            if len(seed) < 2:
                continue
            if seed in title and seed not in matched_terms:
                seed_hits += 1
                if seed not in generic_seeds:
                    specific_seed_hits += 1
                matched_terms.add(seed)
                score += 7 if len(seed) >= 3 else 4

        for keyword in keywords:
            if keyword in matched_terms or keyword not in title:
                continue
            matched_terms.add(keyword)
            score += 4 if len(keyword) >= 5 else 2

        if negative_marker_hit:
            score -= 10

        if category in self.literal_category_match_blacklist and seed_hits == 0:
            return 0

        if (
            category in self.strict_marker_categories
            and not literal_hit
            and not positive_marker_hit
            and specific_seed_hits
            < self.minimum_specific_seed_hits.get(category, 1)
        ):
            return 0

        if score <= 0:
            return 0

        return score

    def score_good_for_keyword(self, good, keyword, terms):
        title = good["title"]
        score = 0
        matched_terms = set()

        if keyword in title:
            score += 12
            matched_terms.add(keyword)

        for term in terms:
            if term in matched_terms or term not in title:
                continue
            matched_terms.add(term)
            score += 6 if len(term) >= 4 else 3

        return score

    def fetch_page_data(self, page_no, page_size):
        response = self.getResponse(page_no=page_no, page_size=page_size)
        parsed = self.parse_jsonp(response.text)
        ret = parsed.get("ret", [])
        if not any(str(item).startswith("SUCCESS") for item in ret):
            raise ValueError("; ".join(ret) or "Unknown response")
        return parsed

    def collect_goods_pool(
        self,
        pages_to_try=8,
        page_size=20,
        max_page=10,
        target_goods_count=None,
        batch_size=5,
    ):
        page_numbers = random.sample(
            range(1, max_page + 1),
            k=min(pages_to_try, max_page),
        )

        goods_map = {}
        page_summaries = []
        attempted_pages = []
        batch_size = max(1, min(batch_size, len(page_numbers)))

        for start in range(0, len(page_numbers), batch_size):
            current_batch = page_numbers[start : start + batch_size]
            attempted_pages.extend(current_batch)
            max_workers = min(batch_size, len(current_batch))

            with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
                future_to_page = {
                    executor.submit(self.fetch_page_data, page_no, page_size): page_no
                    for page_no in current_batch
                }

                for future in concurrent.futures.as_completed(future_to_page):
                    page_no = future_to_page[future]
                    try:
                        parsed = future.result()
                        goods_list = parsed.get("data", {}).get("data", {}).get("list", [])
                        has_more = parsed.get("data", {}).get("data", {}).get("hasMore", False)

                        for goods in goods_list:
                            normalized = self.normalize_good(goods, page_no)
                            if normalized is None:
                                continue
                            goods_map.setdefault(normalized["id"], normalized)

                        page_summaries.append(
                            {
                                "page_no": page_no,
                                "goods_count": len(goods_list),
                                "has_more": has_more,
                            }
                        )
                        print(f"page {page_no} Success, goods={len(goods_list)}")
                    except Exception as e:
                        page_summaries.append(
                            {
                                "page_no": page_no,
                                "goods_count": 0,
                                "has_more": False,
                                "error": str(e),
                            }
                        )
                        print(f"page {page_no} Failed: {e}")

            if target_goods_count and len(goods_map) >= target_goods_count:
                print(
                    f"enough goods collected: {len(goods_map)} >= {target_goods_count}, stop early"
                )
                break

        return {
            "requested_pages": attempted_pages,
            "pages": sorted(page_summaries, key=lambda item: item["page_no"]),
            "goods": list(goods_map.values()),
        }

    def fetchRandomGoods(
        self,
        total_count=40,
        pages_to_try=6,
        page_size=20,
        max_page=10,
        batch_size=5,
    ):
        target_goods_count = min(max(total_count + 8, total_count * 2), 80)
        pool = self.collect_goods_pool(
            pages_to_try=pages_to_try,
            page_size=page_size,
            max_page=max_page,
            target_goods_count=target_goods_count,
            batch_size=batch_size,
        )
        goods_list = pool["goods"]
        random.shuffle(goods_list)
        sampled_goods = goods_list[: min(total_count, len(goods_list))]

        result = {
            "mode": "home_random",
            "meta": {
                "fetched_at": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()),
                "mode": "home_random",
                "requested_pages": pool["requested_pages"],
                "pages_to_try": pages_to_try,
                "page_size": page_size,
                "max_page": max_page,
                "unique_goods": len(goods_list),
                "returned_goods": len(sampled_goods),
            },
            "pages": pool["pages"],
            "goods": sampled_goods,
        }

        if sampled_goods:
            self.data_after_get = (True, result)
            return self.data_after_get

        self.data_after_get = (False, json.dumps(result, ensure_ascii=False, indent=4))
        return self.data_after_get

    def fetchCategoryRandomGoods(
        self,
        total_count=40,
        category_count=3,
        pages_to_try=10,
        page_size=20,
        max_page=10,
        per_category_limit=15,
    ):
        pool = self.collect_goods_pool(
            pages_to_try=pages_to_try,
            page_size=page_size,
            max_page=max_page,
        )
        per_category_limit = max(per_category_limit, total_count)

        category_keywords = {}
        category_match_counts = []
        candidate_categories = list(self.homepage_categories)

        for category in candidate_categories:
            keywords = self.extract_category_keywords(category)
            category_keywords[category] = keywords
            match_count = 0
            for good in pool["goods"]:
                if self.score_good_for_category(good, category, keywords) > 0:
                    match_count += 1
            category_match_counts.append((match_count, random.random(), category))

        category_match_counts.sort(key=lambda item: (-item[0], item[1]))
        positive_categories = [
            category for match_count, _, category in category_match_counts if match_count > 0
        ]
        min_match_threshold = max(3, total_count // max(1, category_count * 4))
        eligible_categories = [
            category
            for match_count, _, category in category_match_counts
            if match_count >= min_match_threshold
        ]
        shortlist_source = eligible_categories or positive_categories
        shortlist = shortlist_source[
            : min(len(shortlist_source), max(category_count * 2, 6))
        ]
        shortlist_scores = [
            (match_count, category)
            for match_count, _, category in category_match_counts
            if category in shortlist
        ]

        chosen_categories = []
        weighted_pool = shortlist_scores[:]
        while weighted_pool and len(chosen_categories) < category_count:
            total_weight = sum(max(match_count, 1) for match_count, _ in weighted_pool)
            threshold = random.uniform(0, total_weight)
            current_weight = 0

            for index, (match_count, category) in enumerate(weighted_pool):
                current_weight += max(match_count, 1)
                if current_weight >= threshold:
                    chosen_categories.append(category)
                    weighted_pool.pop(index)
                    break

        if len(chosen_categories) < category_count:
            for _, _, category in category_match_counts:
                if category not in chosen_categories:
                    chosen_categories.append(category)
                if len(chosen_categories) >= category_count:
                    break

        print("chosen categories:", " / ".join(chosen_categories))
        for category in chosen_categories:
            print(
                f"{category} keywords loaded: {min(len(category_keywords[category]), 10)}+, "
                f"matches={next((count for count, _, name in category_match_counts if name == category), 0)}"
            )

        category_buckets = {category: [] for category in chosen_categories}
        for good in pool["goods"]:
            best_match = None

            for category in chosen_categories:
                score = self.score_good_for_category(
                    good, category, category_keywords[category]
                )
                if score <= 0:
                    continue

                candidate = (score, random.random(), category, good)
                if best_match is None or candidate[:3] > best_match[:3]:
                    best_match = candidate

            if best_match is None:
                continue

            score, tie_breaker, category, matched_good = best_match
            item = dict(matched_good)
            item["category"] = category
            item["match_score"] = score
            category_buckets[category].append((score, tie_breaker, item))

        matched_goods = sum(len(items) for items in category_buckets.values())
        selected_goods = []
        leftovers = []
        available_categories = [
            category for category in chosen_categories if category_buckets[category]
        ]
        per_category_target = max(1, total_count // max(1, len(available_categories)))

        for category in chosen_categories:
            scored_goods = sorted(
                category_buckets[category], key=lambda item: (-item[0], item[1])
            )
            take_count = min(per_category_target, per_category_limit, len(scored_goods))
            selected_goods.extend(item for _, _, item in scored_goods[:take_count])
            leftovers.extend(scored_goods[take_count:per_category_limit])

        leftovers.sort(key=lambda item: (-item[0], item[1]))
        for _, _, item in leftovers:
            if len(selected_goods) >= total_count:
                break
            selected_goods.append(item)

        random.shuffle(selected_goods)
        sampled_goods = selected_goods[: min(total_count, len(selected_goods))]

        result = {
            "mode": "category_random",
            "meta": {
                "fetched_at": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()),
                "mode": "category_random",
                "selected_categories": chosen_categories,
                "requested_pages": pool["requested_pages"],
                "pages_to_try": pages_to_try,
                "page_size": page_size,
                "max_page": max_page,
                "unique_goods": len(pool["goods"]),
                "matched_goods": matched_goods,
                "returned_goods": len(sampled_goods),
                "keyword_source": "taobao_homepage_categories + suggest.taobao.com",
                "category_distribution": {
                    category: len(category_buckets[category]) for category in chosen_categories
                },
            },
            "categories": {
                category: category_keywords[category][:20] for category in chosen_categories
            },
            "pages": pool["pages"],
            "goods": sampled_goods,
        }

        if sampled_goods:
            self.data_after_get = (True, result)
            return self.data_after_get

        self.data_after_get = (False, json.dumps(result, ensure_ascii=False, indent=4))
        return self.data_after_get

    def fetchKeywordRandomGoods(
        self,
        total_count=40,
        keyword_count=5,
        pages_to_try=12,
        page_size=20,
        max_page=16,
    ):
        pool = self.collect_goods_pool(
            pages_to_try=pages_to_try,
            page_size=page_size,
            max_page=max_page,
        )
        goods_list = pool["goods"]
        random.shuffle(goods_list)
        sampled_goods = goods_list[: min(total_count, len(goods_list))]
        search_keywords = self.generate_random_search_keywords(keyword_count=keyword_count)

        print("search keywords:", " / ".join(search_keywords))

        result = {
            "mode": "keyword_random",
            "meta": {
                "fetched_at": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()),
                "mode": "keyword_random",
                "word_source": "jieba dict.txt random sample",
                "search_backend": "random chinese words + deduplicated homepage feed",
                "generated_keywords": search_keywords,
                "requested_pages": pool["requested_pages"],
                "pages_to_try": pages_to_try,
                "page_size": page_size,
                "max_page": max_page,
                "unique_goods": len(goods_list),
                "returned_goods": len(sampled_goods),
            },
            "keywords": [
                {
                    "keyword": keyword,
                    "search_url": self.build_taobao_search_url(keyword),
                }
                for keyword in search_keywords
            ],
            "pages": pool["pages"],
            "goods": sampled_goods,
        }

        if sampled_goods:
            self.data_after_get = (True, result)
            return self.data_after_get

        self.data_after_get = (False, json.dumps(result, ensure_ascii=False, indent=4))
        return self.data_after_get

    def saveData(self):
        if self.data_after_get is None:
            print("No data_after_get, please use getData() or fetchRandomGoods() first")
            return False

        if self.data_after_get[0]:
            with open("data.json", "w", encoding="utf-8") as f:
                json.dump(self.data_after_get[1], f, ensure_ascii=False, indent=4)
            return True

        with open("error.txt", "w", encoding="utf-8") as f:
            f.write(self.data_after_get[1])
        return False

    def printGoods(self):
        if self.data_after_get is None:
            print("No data_after_get, please use getData() or fetchRandomGoods() first")
            return False

        if not self.data_after_get[0]:
            print("Illegal response, not json")
            return False

        goods_list = self.data_after_get[1].get("goods", [])
        for goods in goods_list:
            if goods.get("category"):
                print(f"[{goods['category']}]")
            elif goods.get("search_keyword"):
                print(f"[{goods['search_keyword']}]")
            print(goods["title"])
            print(goods["price"])
            print()
        return True
