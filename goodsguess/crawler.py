import threading

from .api import TaobaoApiMixin
from .constants import (
    API_URL,
    APP_KEY,
    CATEGORY_GENERIC_SEEDS,
    CATEGORY_NEGATIVE_MARKERS,
    CATEGORY_NOISE_KEYWORDS,
    CATEGORY_POSITIVE_MARKERS,
    CATEGORY_SEED_KEYWORDS,
    COOKIES,
    GENERIC_NOISE_WORDS,
    HEADERS,
    HOMEPAGE_CATEGORIES,
    LITERAL_CATEGORY_MATCH_BLACKLIST,
    MINIMUM_SPECIFIC_SEED_HITS,
    PARAMS_TEMPLATE,
    PAYLOAD_TEMPLATE,
    SEARCH_KEYWORD_MODIFIERS,
    STRICT_MARKER_CATEGORIES,
)
from .goods import GoodsMixin
from .keywording import KeywordMixin


class Crawler(KeywordMixin, TaobaoApiMixin, GoodsMixin):
    api_url = API_URL
    app_key = APP_KEY
    homepage_categories = HOMEPAGE_CATEGORIES
    category_seed_keywords = CATEGORY_SEED_KEYWORDS
    generic_noise_words = GENERIC_NOISE_WORDS
    search_keyword_modifiers = SEARCH_KEYWORD_MODIFIERS
    category_noise_keywords = CATEGORY_NOISE_KEYWORDS
    category_generic_seeds = CATEGORY_GENERIC_SEEDS
    category_positive_markers = CATEGORY_POSITIVE_MARKERS
    category_negative_markers = CATEGORY_NEGATIVE_MARKERS
    minimum_specific_seed_hits = MINIMUM_SPECIFIC_SEED_HITS
    strict_marker_categories = STRICT_MARKER_CATEGORIES
    literal_category_match_blacklist = LITERAL_CATEGORY_MATCH_BLACKLIST
    cookies = COOKIES
    headers = HEADERS
    params_template = PARAMS_TEMPLATE
    payload_template = PAYLOAD_TEMPLATE

    def __init__(self):
        self.response = None
        self.data_after_get = None
        self.cookies = dict(type(self).cookies)
        self._token_lock = threading.Lock()
        self._random_word_pool = None
