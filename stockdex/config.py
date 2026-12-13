# File for configuration of the stockdex package

from typing import Literal

RESPONSE_TIMEOUT = 10
RETRY_AFTER_TIMEOUT = 2

VALID_SECURITY_TYPES = Literal["stock", "etf", "cryptocurrency", "index", "commodity"]
VALID_DATA_SOURCES = Literal["justetf", "digrin", "finviz", "macrotrends", "nasdaq"]

JUSTETF_BASE_URL = "https://www.justetf.com/en"
JUSTETF_API_URL = "https://www.justetf.com/api"
NASDAQ_BASE_URL = "https://www.nasdaq.com/market-activity/stocks"
NASDAQ_API_URL = "https://api.nasdaq.com/api"
DIGRIN_BASE_URL = "https://www.digrin.com/stocks/detail"
MACROTRENDS_BASE_URL = "https://www.macrotrends.net/stocks/charts"
FINVIZ_BASE_URL = "https://finviz.com/quote.ashx?t="
