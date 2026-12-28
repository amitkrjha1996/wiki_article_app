"""Testable client for Wikimedia's featured-content API."""

from dataclasses import dataclass
from datetime import date
from html.parser import HTMLParser

import requests


API_URL = (
    "https://api.wikimedia.org/feed/v1/wikipedia/en/featured/"
    "{year}/{month:02d}/{day:02d}"
)
USER_AGENT = (
    "WikiArticleApp/1.0 "
    "(https://github.com/amitkrjha1996/wiki_article_app)"
)


class WikipediaServiceError(RuntimeError):
    """Raised when Wikimedia data cannot be retrieved or parsed."""


class _TextExtractor(HTMLParser):
    """Extract visible text from HTML-formatted display titles."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)

    def get_text(self):
        return " ".join(" ".join(self.parts).split())


def clean_display_title(value):
    """Return a plain-text title from Wikimedia's displaytitle field."""
    parser = _TextExtractor()
    parser.feed(str(value or ""))
    parser.close()
    return parser.get_text()


@dataclass(frozen=True)
class FeaturedArticle:
    title: str
    summary: str
    url: str
    date_label: str
    image_url: str = ""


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
                headers={
                    "User-Agent": USER_AGENT,
                    "Accept": "application/json",
                },
                timeout=self.timeout,
            )
            response.raise_for_status()
            payload = response.json()
        except requests.RequestException as exc:
            raise WikipediaServiceError(
                "Wikimedia could not be reached. Please try again."
            ) from exc
        except ValueError as exc:
            raise WikipediaServiceError(
                "Wikimedia returned an invalid response."
            ) from exc

        article = payload.get("tfa") if isinstance(payload, dict) else None
        if not isinstance(article, dict):
            raise WikipediaServiceError(
                "No featured article was published for this date."
            )

        raw_title = article.get("displaytitle") or article.get("title")
        title = clean_display_title(raw_title)
        summary = article.get("extract") or ""

        desktop = (article.get("content_urls") or {}).get("desktop") or {}
        page_url = desktop.get("page", "")

        thumbnail = article.get("thumbnail") or {}
        image_url = thumbnail.get("source", "")

        if not title or not page_url:
            raise WikipediaServiceError(
                "The featured article data is incomplete."
            )

        return FeaturedArticle(
            title=title,
            summary=str(summary),
            url=str(page_url),
            date_label=target_date.strftime("%B %d, %Y"),
            image_url=str(image_url),
        )
