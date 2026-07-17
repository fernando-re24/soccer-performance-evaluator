"""Article scraper stub.

Future scope: fetch an article URL (returned by `app.research.search`),
extract clean article text (title, body, published date), and hand it to
`app.research.embeddings` for indexing into the `articles` table
(`app.database.models.Article`). Not implemented in the starter project.
"""

from __future__ import annotations

from pydantic import BaseModel


class ScrapedArticle(BaseModel):
    url: str
    title: str
    content: str


def scrape_article(url: str) -> ScrapedArticle | None:
    """Fetch and clean the article at `url`.

    Starter-project stub: always returns None. Will eventually use httpx +
    an HTML content extractor.
    """
    return None
