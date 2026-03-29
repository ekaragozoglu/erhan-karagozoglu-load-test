"""
n11.com — header arama akışı ve arama sonuç listesi yük testi (Locust).
"""

from __future__ import annotations

import logging
import random
import re
from urllib.parse import quote

from locust import HttpUser, between, task

logger = logging.getLogger(__name__)

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": (
        "text/html,application/xhtml+xml,application/xml;q=0.9,"
        "image/avif,image/webp,*/*;q=0.8"
    ),
    "Accept-Language": "tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Upgrade-Insecure-Requests": "1",
}

SEARCH_TERMS = ("laptop", "telefon", "kulaklik", "saat", "tablet")

_LISTING_SIGNALS = re.compile(
    r'class="[^"]*productName[^"]*"'
    r"|data-product-id"
    r"|listingGroup",
    re.IGNORECASE,
)


def _is_waf_or_block_page(html: str) -> bool:
    h = html.lower()
    return (
        "cf-error-details" in html
        or "attention required" in h
        or "you have been blocked" in h
        or "sorry, you have been blocked" in h
    )

def _block_reason_from_html(html: str) -> str:
    h = html.lower()
    if "cloudflare" in h or "cf-ray" in h or "cf-error-details" in h:
        return "cloudflare"
    if "akamai" in h:
        return "akamai"
    if "access denied" in h or "forbidden" in h or "blocked" in h:
        return "generic-block-policy"
    return "unknown-403-policy"
def _log_403_diagnostics(endpoint_name: str, html: str, headers: dict) -> None:
    reason = _block_reason_from_html(html)
    compact_body = re.sub(r"\s+", " ", html).strip()
    snippet = (compact_body[:200] + "...") if len(compact_body) > 200 else compact_body
    server = headers.get("Server", "-")
    cf_ray = headers.get("CF-RAY", "-")
    logger.warning(
        "\n"
        "========== HTTP 403 DIAGNOSTIC ==========\n"
        "endpoint  : %s\n"
        "reason    : %s\n"
        "server    : %s\n"
        "cf-ray    : %s\n"
        "snippet   : %r\n"
        "=========================================",
        endpoint_name,
        reason,
        server,
        cf_ray,
        snippet,
    )

def _listing_signal_count(html: str) -> int:
    return len(_LISTING_SIGNALS.findall(html))


class N11SearchUser(HttpUser):

    wait_time = between(1, 3)
    default_headers = DEFAULT_HEADERS

    @task(3)
    def scenario_home_then_search_listing(self) -> None:
        with self.client.get("/", name="GET /", catch_response=True) as response:
            if response.status_code != 200:
                if response.status_code == 403:
                    _log_403_diagnostics("GET /", response.text, dict(response.headers))
                response.failure(f"Ana sayfa HTTP {response.status_code}")
            elif _is_waf_or_block_page(response.text):
                response.failure("Sayfa engel / doğrulama")
            else:
                response.success()

        term = random.choice(SEARCH_TERMS)
        self._get_search_listing(term)

    @task(1)
    def scenario_direct_search_listing(self) -> None:
        term = random.choice(SEARCH_TERMS)
        self._get_search_listing(term)

    def _get_search_listing(self, term: str) -> None:
        path = f"/arama?q={quote(term)}"
        with self.client.get(path, name="GET /arama?q=*", catch_response=True) as response:
            if response.status_code != 200:
                if response.status_code == 403:
                    _log_403_diagnostics("GET /arama?q=*", response.text, dict(response.headers))
                response.failure(f"Arama HTTP {response.status_code}")
                return
            if _is_waf_or_block_page(response.text):
                response.failure("Arama yanıtı engel / doğrulama sayfası")
                return
            n = _listing_signal_count(response.text)
            logger.debug("Arama q=%s — liste sinyali sayısı: %s", term, n)
            response.success()
