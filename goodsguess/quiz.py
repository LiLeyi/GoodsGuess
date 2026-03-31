import json
import random
import threading
import uuid
from pathlib import Path

from .crawler import Crawler


class QuizService:
    supported_modes = {"home", "category", "keyword"}

    def __init__(self, latest_data_file="data.json", default_mode="home"):
        self.latest_data_file = Path(latest_data_file) if latest_data_file else None
        self.default_mode = self.validate_mode(default_mode)
        self._quiz_lock = threading.Lock()
        self._quizzes = {}

    def validate_mode(self, mode):
        normalized = str(mode or self.default_mode or "home").strip().lower()
        if normalized not in self.supported_modes:
            raise ValueError(
                f"Unsupported quiz mode: {normalized}. "
                f"Expected one of: {', '.join(sorted(self.supported_modes))}"
            )
        return normalized

    def parse_price(self, raw_price):
        if raw_price in (None, ""):
            return None

        text = str(raw_price).strip().replace("￥", "").replace(",", "")
        try:
            value = float(text)
        except ValueError:
            return None

        if value < 0:
            return None
        return round(value, 2)

    def crawl_goods(self, question_count, mode=None):
        crawler = Crawler()
        effective_mode = self.validate_mode(mode or self.default_mode)

        if effective_mode == "category":
            fetch_count = max(question_count * 3, 12)
            result = crawler.fetchCategoryRandomGoods(
                total_count=fetch_count,
                category_count=min(max(2, question_count // 2), 4),
                pages_to_try=max(8, question_count + 2),
                page_size=20,
                max_page=16,
                per_category_limit=max(question_count, 8),
            )
        elif effective_mode == "keyword":
            fetch_count = max(question_count * 3, 12)
            result = crawler.fetchKeywordRandomGoods(
                total_count=fetch_count,
                keyword_count=min(max(3, question_count), 6),
                pages_to_try=max(8, question_count + 2),
                page_size=20,
                max_page=16,
            )
        else:
            fetch_count = max(question_count * 2, 10)
            result = crawler.fetchRandomGoods(
                total_count=fetch_count,
                pages_to_try=min(max(3, question_count), 6),
                page_size=30,
                max_page=16,
                batch_size=2,
            )

        ok, payload = result
        if not ok:
            raise ValueError("Crawler failed to fetch goods")

        if self.latest_data_file is not None:
            self.latest_data_file.write_text(
                json.dumps(payload, ensure_ascii=False, indent=4),
                encoding="utf-8",
            )

        return payload, effective_mode

    def extract_valid_goods(self, payload):
        goods = payload.get("goods", [])
        valid_goods = []

        for good in goods:
            price_value = self.parse_price(good.get("price"))
            if price_value is None:
                continue

            item = dict(good)
            item["price_value"] = price_value
            valid_goods.append(item)

        if not valid_goods:
            raise ValueError("No goods with valid prices were found from crawler result")

        return valid_goods

    def _build_display_questions(self, quiz, hint_level=None):
        effective_hint_level = quiz["hint_level"] if hint_level is None else hint_level
        questions = []
        for item in quiz["items"]:
            question = {
                "question_id": item["question_id"],
                "image_url": item.get("image_url", ""),
            }
            if effective_hint_level >= 1:
                question["title"] = item.get("title", "")
            questions.append(question)
        return questions

    def _build_quiz_resource(self, quiz, hint_level=None):
        return {
            "id": quiz["id"],
            "mode": quiz["mode"],
            "hint_level": quiz["hint_level"] if hint_level is None else hint_level,
            "question_count": len(quiz["items"]),
            "questions": self._build_display_questions(quiz, hint_level=hint_level),
            "source": quiz["source"],
        }

    def create_quiz(self, question_count, hint_level=0, mode=None):
        if question_count <= 0:
            raise ValueError("question_count must be greater than 0")

        crawl_payload, effective_mode = self.crawl_goods(question_count, mode=mode)
        goods = self.extract_valid_goods(crawl_payload)
        random.shuffle(goods)
        selected_goods = goods[: min(question_count, len(goods))]

        if not selected_goods:
            raise ValueError("No goods available for quiz generation")

        quiz_id = uuid.uuid4().hex
        quiz_items = []
        for index, good in enumerate(selected_goods, start=1):
            quiz_items.append(
                {
                    "question_id": f"q{index}",
                    "id": good.get("id", ""),
                    "title": good.get("title", ""),
                    "image_url": good.get("image_url", ""),
                    "item_url": good.get("item_url", ""),
                    "actual_price": good["price_value"],
                }
            )

        quiz = {
            "id": quiz_id,
            "mode": effective_mode,
            "hint_level": hint_level,
            "items": quiz_items,
            "source": crawl_payload.get("meta", {}),
        }

        with self._quiz_lock:
            self._quizzes[quiz_id] = quiz

        return self._build_quiz_resource(quiz)

    def get_quiz(self, quiz_id, hint_level=None):
        with self._quiz_lock:
            quiz = self._quizzes.get(quiz_id)

        if not quiz:
            raise ValueError("quiz_id is invalid or has expired")

        return self._build_quiz_resource(quiz, hint_level=hint_level)

    def grade_quiz(self, quiz_id, answers):
        with self._quiz_lock:
            quiz = self._quizzes.get(quiz_id)

        if not quiz:
            raise ValueError("quiz_id is invalid or has expired")

        answer_map = {}
        for answer in answers:
            question_id = str(answer.get("question_id", "")).strip()
            guess_price = self.parse_price(answer.get("price"))
            if not question_id:
                continue
            if guess_price is None:
                raise ValueError(f"Invalid price answer for question: {question_id}")
            answer_map[question_id] = guess_price

        results = []
        percent_diffs = []

        for item in quiz["items"]:
            question_id = item["question_id"]
            if question_id not in answer_map:
                raise ValueError(f"Missing answer for question: {question_id}")

            actual_price = item["actual_price"]
            guess_price = answer_map[question_id]
            if actual_price == 0:
                percent_diff = 0.0 if guess_price == 0 else 100.0
            else:
                percent_diff = abs(guess_price - actual_price) / actual_price * 100

            percent_diff = round(percent_diff, 2)
            percent_diffs.append(percent_diff)
            results.append(
                {
                    "question_id": question_id,
                    "title": item["title"],
                    "image_url": item["image_url"],
                    "item_url": item["item_url"],
                    "guess_price": guess_price,
                    "actual_price": actual_price,
                    "percent_diff": percent_diff,
                }
            )

        average_percent_diff = round(sum(percent_diffs) / len(percent_diffs), 2)
        trimmed_percent_diffs = sorted(percent_diffs)[1:-1]
        if trimmed_percent_diffs:
            trimmed_average_percent_diff = round(
                sum(trimmed_percent_diffs) / len(trimmed_percent_diffs),
                2,
            )
            trimmed_average_note = "已去掉最高误差和最低误差"
        else:
            trimmed_average_percent_diff = average_percent_diff
            trimmed_average_note = "题目少于 3 道，去最高最低后的平均误差等于普通平均误差"

        return {
            "quiz_id": quiz_id,
            "mode": quiz["mode"],
            "question_count": len(results),
            "average_percent_diff": average_percent_diff,
            "trimmed_average_percent_diff": trimmed_average_percent_diff,
            "trimmed_average_note": trimmed_average_note,
            "results": results,
        }
