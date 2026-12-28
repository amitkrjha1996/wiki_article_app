from datetime import date
import requests
import pytest
from app.services.wikipedia import FeaturedArticle, WikipediaService, WikipediaServiceError

class FakeResponse:
    def __init__(self,payload=None,error=None): self.payload=payload or {}; self.error=error
    def raise_for_status(self):
        if self.error: raise self.error
    def json(self): return self.payload
class FakeSession:
    def __init__(self,response): self.response=response; self.call=None
    def get(self,url,**kwargs): self.call=(url,kwargs); return self.response

def payload():
    return {"featured":{"article":{"title":"Example article","extract":"A concise summary.","content_urls":{"desktop":{"page":"https://en.wikipedia.org/wiki/Example"}}}}}

def test_returns_featured_article():
    session=FakeSession(FakeResponse(payload())); article=WikipediaService(session=session).get_featured_article(date(2025,1,2))
    assert article==FeaturedArticle("Example article","A concise summary.","https://en.wikipedia.org/wiki/Example","January 02, 2025")
    assert "/2025/01/02" in session.call[0]; assert session.call[1]["timeout"]==(3.05,10.0)

def test_missing_article_raises_clear_error():
    with pytest.raises(WikipediaServiceError,match="No featured article"):
        WikipediaService(session=FakeSession(FakeResponse({"featured":{}}))).get_featured_article(date(2025,1,2))

def test_http_error_is_wrapped():
    with pytest.raises(WikipediaServiceError,match="could not be reached"):
        WikipediaService(session=FakeSession(FakeResponse(error=requests.Timeout()))).get_featured_article(date(2025,1,2))

def test_incomplete_article_raises_clear_error():
    with pytest.raises(WikipediaServiceError,match="incomplete"):
        WikipediaService(session=FakeSession(FakeResponse({"featured":{"article":{"title":"No URL"}}}))).get_featured_article(date(2025,1,2))
