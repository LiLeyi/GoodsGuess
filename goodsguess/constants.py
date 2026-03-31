API_URL = "https://h5api.m.taobao.com/h5/mtop.taobao.pc.growth.sem.homegoodfeed/1.0/"
APP_KEY = "12574478"

HOMEPAGE_CATEGORIES = [
    "女装",
    "男装",
    "美妆",
    "母婴",
    "童装",
    "数码",
    "家电",
    "家具",
    "食品",
    "生鲜",
    "宠物",
    "运动",
    "户外",
    "男鞋",
    "女鞋",
    "箱包",
    "珠宝",
    "健康",
]

CATEGORY_SEED_KEYWORDS = {
    "女装": ["连衣裙", "半身裙", "上衣", "外套", "衬衫", "裤子", "针织衫"],
    "男装": ["短袖", "衬衫", "外套", "卫衣", "裤子", "夹克", "T恤"],
    "美妆": ["口红", "粉底", "面膜", "眼影", "护肤", "彩妆", "精华"],
    "母婴": ["奶瓶", "尿裤", "婴儿", "宝宝", "辅食", "玩具", "湿巾"],
    "童装": ["男童", "女童", "儿童", "宝宝", "套装", "外套", "裤子"],
    "数码": ["耳机", "音箱", "相机", "平板", "充电宝", "鼠标", "键盘"],
    "家电": ["冰箱", "洗衣机", "空调", "电饭煲", "油烟机", "风扇", "热水器"],
    "家具": ["沙发", "桌子", "椅子", "柜子", "书架", "床", "茶几"],
    "食品": ["零食", "饼干", "面包", "牛奶", "坚果", "饮料", "咖啡"],
    "生鲜": ["水果", "蔬菜", "海鲜", "牛肉", "鸡蛋", "虾", "橙子"],
    "宠物": ["猫粮", "狗粮", "猫砂", "逗猫", "牵引绳", "宠物窝", "冻干"],
    "运动": ["跑鞋", "瑜伽", "篮球", "羽毛球", "速干", "运动裤", "跳绳"],
    "户外": ["露营", "帐篷", "折叠椅", "登山", "野餐", "冲锋衣", "睡袋"],
    "男鞋": ["板鞋", "跑鞋", "皮鞋", "拖鞋", "休闲鞋", "帆布鞋"],
    "女鞋": ["凉鞋", "高跟鞋", "单鞋", "靴子", "小白鞋", "乐福鞋"],
    "箱包": ["拉杆箱", "双肩包", "单肩包", "托特包", "斜挎包", "旅行箱"],
    "珠宝": ["项链", "耳环", "戒指", "手链", "吊坠", "手镯"],
    "健康": ["理疗", "保健", "按摩", "护具", "泡脚", "艾草", "营养"],
}

GENERIC_NOISE_WORDS = {
    "新款",
    "今年",
    "流行",
    "爆款",
    "旗舰店",
    "专营店",
    "专卖店",
    "官方",
    "进口",
    "领券",
    "优惠券",
    "惊喜价",
    "直播",
    "同款",
    "店",
}

SEARCH_KEYWORD_MODIFIERS = [
    "新款",
    "夏季",
    "春季",
    "百搭",
    "显瘦",
    "套装",
    "宽松",
    "高级感",
    "便携",
    "家用",
    "儿童",
    "户外",
    "速干",
    "大容量",
]

CATEGORY_NOISE_KEYWORDS = {
    "食品": {"食品袋", "保鲜袋", "密封袋", "塑料袋", "包装袋", "一次性", "手套"},
    "美妆": {"进口", "惊喜价", "领券", "收纳", "置物架"},
    "童装": {"女装", "男装", "孕妇装"},
    "健康": {"健康秤", "健康码", "食品"},
}

CATEGORY_GENERIC_SEEDS = {
    "女装": {"外套", "上衣", "裤子"},
    "男装": {"外套", "短袖", "裤子"},
}

CATEGORY_POSITIVE_MARKERS = {
    "女装": {"女装", "女士", "女款", "连衣裙", "半身裙", "吊带", "长裙"},
    "男装": {"男装", "男士", "男款", "男生"},
    "童装": {"童装", "男童", "女童", "儿童", "宝宝", "婴儿"},
    "母婴": {"母婴", "宝宝", "婴儿", "新生儿", "奶瓶", "尿裤"},
    "男鞋": {"男鞋", "男款"},
    "女鞋": {"女鞋", "女款"},
}

CATEGORY_NEGATIVE_MARKERS = {
    "女装": {"男装", "男士", "男款"},
    "男装": {"女装", "女士", "女款", "连衣裙", "半身裙", "吊带", "长裙", "女童", "宝宝", "婴儿", "公主"},
    "童装": {"男装", "女装", "男士", "女士"},
    "母婴": {"男装", "女装"},
    "男鞋": {"女鞋", "女款"},
    "女鞋": {"男鞋", "男款"},
}

MINIMUM_SPECIFIC_SEED_HITS = {
    "女装": 1,
    "男装": 2,
    "童装": 1,
    "母婴": 1,
    "男鞋": 1,
    "女鞋": 1,
}

STRICT_MARKER_CATEGORIES = {"女装", "男装", "童装", "母婴", "男鞋", "女鞋"}
LITERAL_CATEGORY_MATCH_BLACKLIST = {"食品", "健康"}

COOKIES = {
    "cna": "unaBICHXYHwCAXL2zd6i9iU3",
    "cookie2": "1765b0365e5185d2a5a4c8370d9c7044",
    "_tb_token_": "31eee58714eee",
    "mtop_partitioned_detect": "1",
    "_m_h5_tk": "22f51db55ca604298e337b3cecd11425_1774865369467",
    "_m_h5_tk_enc": "0b373aaeab68ed88045887678e840203",
    "xlly_s": "1",
    "x5secdata": "xgf51261216b8e5f88jae78a9c5874b5634b27caf87fbc37b12d1774855787a-717315356a1038868164abaad3eaa33b5ed0d7a1298be2dd7895a1712c6486da__bx__h5api.m.taobao.com:443/h5/mtop.relationrecommend.wirelessrecommend.recommend/2.0",
    "3PcFlag": "1774855787297",
    "tfstk": "g0gtqqsu6pvg0hYBeNxno29887OhXHcaRAl5o-2GcvHKNbWgc-xZHoHmLoggSfDdhvGzCs4_noCxdvngCrvahZH3LCzmjf4xkx4_0c20I-UxgYdHEUYo_fz4hLvkrHktPuaPcis1nJZQwrF6UvlMrfz4lpfhl3Y-_AbicZ2bGWOLiSXfCxZ1dkN4dSs_lxwQA7NlCrajhBeQw75115afdwNYd-ablxaB9S2Q1rajhXOLgj7BiJs4hZnIGHrkq6GdlZgL6ktn1JaTkIVaXalTpZ9S05LUFfwdlZw-ZBlr9fvOzX4ZlYFoIe_tejGrck3AdLeqJXgscXW9OzhKx0qtvd_YKVVYVrZdGZGK1JqIlzT5pWoIsmgZBsQb_V0uD8rpGZr0R4qSVAC2aXa_GxrroL7aCjGrz04JWTPtAbUd4_0oyesOE8FcfBdd0ir_TuA9uPSqdgH498A9miS4x3NLEBdd0ir_TWekt4IV0kx5.",
    "isg": "BGho3pfBlcF4kbd1WjF7XIuZOVZ6kcybhWqelyKd_eNSfQrnyqMBKrizdRWNzYRz",
}

HEADERS = {
    "accept": "*/*",
    "accept-language": "zh-CN,zh;q=0.9",
    "referer": "https://www.taobao.com/",
    "sec-ch-ua": '"Chromium";v="146", "Not-A.Brand";v="24", "Google Chrome";v="146"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Windows"',
    "sec-fetch-dest": "script",
    "sec-fetch-mode": "no-cors",
    "sec-fetch-site": "same-site",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36",
}

PARAMS_TEMPLATE = {
    "jsv": "2.7.2",
    "appKey": APP_KEY,
    "v": "1.0",
    "timeout": "10000",
    "dataType": "jsonp",
    "valueType": "original",
    "jsonpIncPrefix": "tbpc",
    "ttid": "1@tbwang_windows_1.0.0#pc",
    "api": "mtop.taobao.pc.growth.sem.homeGoodFeed",
    "type": "originaljsonp",
    "callback": "mtopjsonptbpc26",
}

PAYLOAD_TEMPLATE = {
    "channelSrp": "bingSomama",
    "bc_fl_src": "tbsite_T9W2LtnM",
    "semFor": "alimama",
    "subChannel": "ulandHome",
    "clk1": "aea83ca9e234ecb917c9ad460658071c",
    "refpid": "mm_2898300158_3078300397_115665800437",
    "bd_vid": "",
    "qhclickid": "",
    "msclkid": "9674ca7f8554198e0b2fa3b5a08a0395",
    "sourceid": "",
}
