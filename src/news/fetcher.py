"""
News fetching from multiple sources using NewsAPI.
"""

import requests
from datetime import datetime, timedelta
from typing import Optional, List, Dict

from ..config import settings, NEWS_CATEGORIES


class NewsFetcher:
    """
    Fetches news from NewsAPI with support for different categories and sources.
    """

    BASE_URL = "https://newsapi.org/v2"

    def __init__(self):
        if not settings.news_api_key:
            raise ValueError("NewsAPI key not configured. Check your .env file.")

        self.api_key = settings.news_api_key
        self.max_articles = settings.max_articles_per_query

    def _make_request(self, endpoint: str, params: dict) -> dict:
        """Make a request to NewsAPI."""
        params["apiKey"] = self.api_key
        url = f"{self.BASE_URL}/{endpoint}"

        response = requests.get(url, params=params, timeout=10)

        if response.status_code == 401:
            raise ValueError("Invalid NewsAPI key")
        elif response.status_code == 429:
            raise RuntimeError("NewsAPI rate limit exceeded")
        elif response.status_code != 200:
            raise RuntimeError(f"NewsAPI error: {response.status_code}")

        return response.json()

    def get_top_headlines(
        self,
        category: str = "business",
        country: str = "us",
        query: Optional[str] = None,
        limit: Optional[int] = None
    ) -> List[Dict]:
        """
        Get top headlines for a category.

        Args:
            category: News category (business, technology, etc.)
            country: Country code (us, in, etc.)
            query: Optional search query
            limit: Max number of articles

        Returns:
            List of article dictionaries
        """
        params = {
            "category": category,
            "country": country,
            "pageSize": limit or self.max_articles,
        }

        if query:
            params["q"] = query

        data = self._make_request("top-headlines", params)
        return self._process_articles(data.get("articles", []))

    def search_news(
        self,
        query: str,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
        sort_by: str = "relevancy",
        limit: Optional[int] = None
    ) -> List[Dict]:
        """
        Search for news articles.

        Args:
            query: Search query
            from_date: Start date for articles
            to_date: End date for articles
            sort_by: Sort order (relevancy, popularity, publishedAt)
            limit: Max number of articles

        Returns:
            List of article dictionaries
        """
        # Default to last 7 days
        if not from_date:
            from_date = datetime.now() - timedelta(days=7)

        params = {
            "q": query,
            "from": from_date.strftime("%Y-%m-%d"),
            "sortBy": sort_by,
            "pageSize": limit or self.max_articles,
            "language": "en",
        }

        if to_date:
            params["to"] = to_date.strftime("%Y-%m-%d")

        data = self._make_request("everything", params)
        return self._process_articles(data.get("articles", []))

    def get_finance_news(self, query: Optional[str] = None) -> List[Dict]:
        """
        Get finance/business news.

        Args:
            query: Optional specific query

        Returns:
            List of finance articles
        """
        # Combine query with finance keywords
        finance_keywords = NEWS_CATEGORIES["finance"]["keywords"]
        base_query = " OR ".join(finance_keywords[:3])  # stocks OR market OR economy

        if query:
            full_query = f"({query}) AND ({base_query})"
        else:
            full_query = base_query

        return self.search_news(full_query, sort_by="publishedAt")

    def get_tech_news(self, query: Optional[str] = None) -> List[Dict]:
        """
        Get technology news.

        Args:
            query: Optional specific query

        Returns:
            List of tech articles
        """
        tech_keywords = NEWS_CATEGORIES["tech"]["keywords"]
        base_query = " OR ".join(tech_keywords[:3])

        if query:
            full_query = f"({query}) AND ({base_query})"
        else:
            full_query = base_query

        return self.search_news(full_query, sort_by="publishedAt")

    def get_stock_news(self, symbol: str) -> List[Dict]:
        """
        Get news for a specific stock.

        Args:
            symbol: Stock symbol (e.g., TSLA, AAPL)

        Returns:
            List of articles about the stock
        """
        # Search for company name or symbol
        query = f"{symbol} stock"
        return self.search_news(query, sort_by="publishedAt")

    def _process_articles(self, articles: List[Dict]) -> List[Dict]:
        """
        Process and clean article data.

        Args:
            articles: Raw articles from API

        Returns:
            Cleaned article list
        """
        processed = []

        for article in articles:
            if not article.get("title") or article.get("title") == "[Removed]":
                continue

            processed.append({
                "title": article.get("title", ""),
                "description": article.get("description", ""),
                "content": article.get("content", ""),
                "source": article.get("source", {}).get("name", "Unknown"),
                "url": article.get("url", ""),
                "image_url": article.get("urlToImage", ""),
                "published_at": article.get("publishedAt", ""),
                "author": article.get("author", "Unknown"),
            })

        return processed


def get_news_summary(topic: str = "finance") -> str:
    """
    Quick function to get a news summary.

    Args:
        topic: 'finance' or 'tech'

    Returns:
        Formatted news summary string
    """
    fetcher = NewsFetcher()

    if topic == "finance":
        articles = fetcher.get_finance_news()
    elif topic == "tech":
        articles = fetcher.get_tech_news()
    else:
        articles = fetcher.get_top_headlines()

    if not articles:
        return "No news found."

    lines = [f"Top {topic.title()} News:\n"]
    for i, article in enumerate(articles[:5], 1):
        lines.append(f"{i}. {article['title']}")
        lines.append(f"   Source: {article['source']}")
        lines.append("")

    return "\n".join(lines)
