"""
Base class for ticker objects to inherit from
"""

import time
from functools import lru_cache
from typing import Union

from bs4 import BeautifulSoup
from curl_cffi import requests

from stockdex.config import MACROTRENDS_BASE_URL, RESPONSE_TIMEOUT
from stockdex.exceptions import ProviderBlockedError, RateLimitError
from stockdex.lib import get_user_agent


class TickerBase:
    session = requests.Session(impersonate="chrome110")

    # Timestamp of the last request, to throttle calls to the data sources
    _last_external_request_time: float = 0.0
    _external_request_delay: float = 5.0  # seconds between requests
    # How often to retry an HTTP 403 (bot protection) and how long to wait
    forbidden_retries: int = 5
    forbidden_retry_delay: float = 10.0

    def get_response(self, url: str, headers: dict = None) -> requests.Response:
        """
        GET ``url`` with the shared session

        ``headers`` are merged into the default headers, e.g.
        ``{"Accept": "application/json"}`` for JSON APIs that also serve XML.
        """
        # Throttle requests to avoid rate limiting
        elapsed = time.time() - TickerBase._last_external_request_time
        if elapsed < self._external_request_delay:
            time.sleep(self._external_request_delay - elapsed)
        headers = {"User-Agent": get_user_agent(), **(headers or {})}

        response = self.session.get(url, headers=headers, timeout=RESPONSE_TIMEOUT)
        TickerBase._last_external_request_time = time.time()

        if response.status_code == 200:
            return response

        # Do not retry a confirmed rate limit. Retrying a large test suite here
        # amplifies the problem and hides the signal from the test runner.
        if response.status_code == 429:
            raise RateLimitError(url, response.headers.get("Retry-After"))

        if response.status_code == 403:
            for _ in range(self.forbidden_retries):
                time.sleep(self.forbidden_retry_delay)
                response = self.session.get(
                    url, headers=headers, timeout=RESPONSE_TIMEOUT
                )
                TickerBase._last_external_request_time = time.time()
                if response.status_code == 200:
                    return response
                if response.status_code == 429:
                    raise RateLimitError(url, response.headers.get("Retry-After"))

        if response.status_code in (401, 403):
            raise ProviderBlockedError(url, response.status_code)

        raise RuntimeError(
            f"Failed to fetch URL (status {response.status_code}): {url}"
        )

    def find_parent_by_text(
        self,
        soup: BeautifulSoup,
        tag: str,
        text: str,
        condition: dict = {},
        skip: int = 0,
    ) -> Union[None, str]:
        """
        Method that finds the parent of a tag by its text from a BeautifulSoup object

        Args:
        ----------
        soup: BeautifulSoup
            The BeautifulSoup object to search
        tag: str
            The tag to search for
        text: str
            The text to search for
        condition: dict
            The condition to search for
        skip: int
            The number of elements to skip before returning the parent

        Returns:
        ----------
        Union[None, str]: The parent of the tag if it exists, None otherwise
        """
        for element in soup.find_all(tag, condition):
            if text in element.get_text():
                for _ in range(skip):
                    element = element.find_next(tag)
                return element
        return None

    @lru_cache(maxsize=None)
    def get_company_slug(self, ticker: str) -> str:
        """
        Retrieve the company slug for the given ticker using macrotrends.


        :param ticker: The stock ticker symbol
        :return: The company slug, e.g. "BAC" -> "bank-of-america"
        """
        url = f"{MACROTRENDS_BASE_URL}/{ticker}/TBD/income-statement"
        response = self.get_response(url)
        company_slug = response.url.split("/")[-2]

        return company_slug
