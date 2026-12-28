"""Testable client for Wikimedia's featured-content API."""
from dataclasses import dataclass
from datetime import date

import requests

API_URL = "https://api.wikimedia.org/feed/v1/wikipedia/en/featured/{year}/{month:02d}/{day:02d}"
USER_AGENT = "WikiArticleApp/1.0 (https://github.com/amitkrjha1996/wiki_article_app)"


class WikipediaServiceError(RuntimeError):
    """Raised when Wikimedia data cannot be retrieved or parsed."""


@dataclass(frozen=True)
class FeaturedArticle:
    title: str
    summary: str
    url: str
    date_label: str


class WikipediaService:
    def __init__(self, timeout=(3.05, 10.0), session=None):
        self.timeout = timeout
        self.session = session or requests.Session()

    def get_featured_article(self, target_date=None):
        target_date = target_date or date.today()
        url = API_URL.format(
            year=target_date.year,
            month=target_date.month,
            day=target_date.day,
        )
        try:
            response = self.session.get(
                url,
                headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
                timeout=self.timeout,
            )
            response.raise_for_status()
            payload = response.json()
        except requests.RequestException as exc:
            raise WikipediaServiceError(
                "Wikimedia could not be reached. Please try again."
            ) from exc
        except ValueError as exc:
            raise WikipediaServiceError("Wikimedia returned an invalid response.") from exc

        # The Wikimedia featured feed exposes the featured article as top-level "tfa".
        article = payload.get("tfa") if isinstance(payload, dict) else None
        if not isinstance(article, dict):
            raise WikipediaServiceError("No featured article was published for this date.")

        title = article.get("displaytitle") or article.get("title")
        summary = article.get("extract") or ""
        page_url = (article.get("content_urls") or {}).get("desktop", {}).get("page", "")
        if not title or not page_url:
            raise WikipediaServiceError("The featured article data is incomplete.")

        return FeaturedArticle(
            title=str(title),
            summary=str(summary),
            url=str(page_url),
            date_label=target_date.strftime("%B %d, %Y"),
        )
