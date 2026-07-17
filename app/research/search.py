"""Web search stub.

Future scope: given a player/match, query a web search API (or a
provider-specific search tool) for relevant news articles and return
candidate URLs + snippets for the scraper to fetch. Not implemented in the
starter project — the Research Agent (`app.agents.research`) calls this and
currently always gets an empty result, which is a valid/expected state, not
an error.
"""

from __future__ import annotations

from pydantic import BaseModel


class SearchResult(BaseModel):
    title: str
    url: str
    snippet: str


def search_articles(query: str, *, max_results: int = 5) -> list[SearchResult]:
    """Search the web for articles relevant to `query`.

    Starter-project stub: always returns an empty list. Will eventually call
    a search API (e.g. Bing/Serper/Tavily) and return candidate results for
    `app.research.scraper.scrape_article`.
    """
    return []
