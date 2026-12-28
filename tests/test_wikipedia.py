from datetime import date

import pytest
import requests

from app.services.wikipedia import (
    FeaturedArticle,
    WikipediaService,
    WikipediaServiceError,
    clean_display_title,
)


class FakeResponse:
    def __init__(self, payload=None, error=None):
        self.payload = payload or {}
        self.error = error

    def raise_for_status(self):
        if self.error:
            raise self.error

    def json(self):
        return self.payload


class FakeSession:
    def __init__(self, response):
        self.response = response
        self.call = None

    def get(self, url, **kwargs):
        self.call = (url, kwargs)
        return self.response


def article_payload():
    return {
        "tfa": {
            "title": "Example article",
            "displaytitle": (
                '<span lang="en"><span class="mw-page-title-main">'
                "Example article</span></span>"
            ),
            "extract": "A concise summary.",
            "thumbnail": {
                "source": "https://upload.wikimedia.org/example.jpg"
            },
            "content_urls": {
                "desktop": {"page": "https://en.wikipedia.org/wiki/Example"}
            },
        }
    }


def test_returns_featured_article():
    session = FakeSession(FakeResponse(article_payload()))
    article = WikipediaService(session=session).get_featured_article(date(2025, 1, 2))

    assert article == FeaturedArticle(
        "Example article",
        "A concise summary.",
        "https://en.wikipedia.org/wiki/Example",
        "January 02, 2025",
        "https://upload.wikimedia.org/example.jpg",
    )
    assert "/2025/01/02" in session.call[0]
    assert session.call[1]["timeout"] == (3.05, 10.0)


def test_display_title_html_is_cleaned():
    value = '<span lang="en"><b>Ice core</b></span>'
    assert clean_display_title(value) == "Ice core"


def test_missing_article_raises_clear_error():
    service = WikipediaService(session=FakeSession(FakeResponse({})))
    with pytest.raises(WikipediaServiceError, match="No featured article"):
        service.get_featured_article(date(2025, 1, 2))


def test_http_error_is_wrapped():
    service = WikipediaService(
        session=FakeSession(FakeResponse(error=requests.Timeout()))
    )
    with pytest.raises(WikipediaServiceError, match="could not be reached"):
        service.get_featured_article(date(2025, 1, 2))


def test_incomplete_article_raises_clear_error():
    service = WikipediaService(
        session=FakeSession(FakeResponse({"tfa": {"title": "No URL"}}))
    )
    with pytest.raises(WikipediaServiceError, match="incomplete"):
        service.get_featured_article(date(2025, 1, 2))


def test_invalid_json_is_wrapped():
    class InvalidJsonResponse(FakeResponse):
        def json(self):
            raise ValueError("invalid json")

    service = WikipediaService(session=FakeSession(InvalidJsonResponse()))
    with pytest.raises(WikipediaServiceError, match="invalid response"):
        service.get_featured_article(date(2025, 1, 2))
