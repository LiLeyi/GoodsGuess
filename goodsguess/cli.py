import argparse

from .crawler import Crawler
from .webapp import run_server


def main():
    parser = argparse.ArgumentParser(description="Taobao random goods crawler")
    parser.add_argument(
        "mode",
        nargs="?",
        default="home",
        choices=["home", "category", "keyword", "serve"],
        help="home: homepage random, category: random categories, keyword: random search keywords, serve: start local quiz web app",
    )
    parser.add_argument("--count", type=int, default=40, help="goods count")
    parser.add_argument("--pages", type=int, default=6, help="random pages to fetch")
    parser.add_argument("--page-size", type=int, default=20, help="page size")
    parser.add_argument("--max-page", type=int, default=16, help="max page index")
    parser.add_argument(
        "--category-count",
        type=int,
        default=3,
        help="how many random categories to choose in category mode",
    )
    parser.add_argument(
        "--keyword-count",
        type=int,
        default=5,
        help="how many random search keywords to generate in keyword mode",
    )
    parser.add_argument("--host", default="127.0.0.1", help="web server host")
    parser.add_argument("--port", type=int, default=8000, help="web server port")
    parser.add_argument("--data-file", default="data.json", help="quiz data file path")
    parser.add_argument(
        "--quiz-mode",
        default="home",
        choices=["home", "category", "keyword"],
        help="default quiz mode for server",
    )
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="do not auto open browser when serving web app",
    )
    args = parser.parse_args()

    if args.mode == "serve":
        run_server(
            host=args.host,
            port=args.port,
            data_file=args.data_file,
            quiz_mode=args.quiz_mode,
            open_browser=not args.no_browser,
        )
        return

    crawler = Crawler()

    if args.mode == "category":
        crawler.fetchCategoryRandomGoods(
            total_count=args.count,
            category_count=args.category_count,
            pages_to_try=max(args.pages, 12),
            page_size=args.page_size,
            max_page=args.max_page,
        )
    elif args.mode == "keyword":
        crawler.fetchKeywordRandomGoods(
            total_count=args.count,
            keyword_count=args.keyword_count,
            pages_to_try=max(args.pages, 12),
            page_size=args.page_size,
            max_page=args.max_page,
        )
    else:
        crawler.fetchRandomGoods(
            total_count=args.count,
            pages_to_try=args.pages,
            page_size=args.page_size,
            max_page=args.max_page,
        )

    crawler.saveData()
    crawler.printGoods()
