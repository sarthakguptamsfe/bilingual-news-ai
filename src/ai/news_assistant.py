"""
Main News Assistant that orchestrates all components.
This is the brain of the application.
"""

from typing import Optional
import re

from .claude_client import ClaudeClient
from ..news.fetcher import NewsFetcher
from ..news.financial import FinancialData
from ..config import settings


class NewsAssistant:
    """
    Main assistant that combines news fetching, financial data,
    and AI to provide intelligent news assistance.
    """

    def __init__(self):
        self.claude = ClaudeClient()
        self.news = NewsFetcher()
        self.finance = FinancialData()
        self._language = settings.default_language
        self._conversation_history = []

    @property
    def language(self) -> str:
        return self._language

    @language.setter
    def language(self, value: str):
        self._language = value
        self.claude.language = value

    def process_query(self, query: str) -> dict:
        """
        Process a user query and return appropriate response.

        Args:
            query: User's question or request

        Returns:
            Dictionary with response and metadata
        """
        # Detect intent and language
        intent = self.claude.detect_intent(query)

        # Update language if detected differently
        if intent.get("language") == "hi" and self._language == "en":
            self._language = "hi"
            self.claude.language = "hi"

        # Route to appropriate handler
        if intent["intent"] == "stock_query":
            return self._handle_stock_query(query, intent)
        elif intent["intent"] == "news_query":
            return self._handle_news_query(query, intent)
        elif intent["intent"] == "explanation_request":
            return self._handle_explanation(query, intent)
        else:
            return self._handle_general_chat(query)

    def _handle_stock_query(self, query: str, intent: dict) -> dict:
        """Handle stock-related queries."""
        entities = intent.get("entities", {})

        # Extract stock symbol
        symbol = entities.get("stock_symbol")
        if not symbol:
            # Try to extract from query
            symbol = self._extract_stock_symbol(query)

        if symbol:
            # Get stock data
            stock_data = self.finance.get_stock_quote(symbol)

            if "error" not in stock_data:
                # Get related news
                try:
                    news = self.news.get_stock_news(symbol)[:3]
                except Exception:
                    news = []

                # Generate explanation
                explanation = self.claude.explain_stock(stock_data, self._language)

                return {
                    "type": "stock",
                    "response": explanation,
                    "data": {
                        "stock": stock_data,
                        "news": news
                    },
                    "language": self._language
                }

        # Fallback to general chat if no symbol found
        return self._handle_general_chat(query)

    def _handle_news_query(self, query: str, intent: dict) -> dict:
        """Handle news-related queries."""
        topic = intent.get("topic", "general")

        try:
            # Fetch appropriate news
            if topic == "finance":
                articles = self.news.get_finance_news(query)
            elif topic == "tech":
                articles = self.news.get_tech_news(query)
            else:
                articles = self.news.search_news(query)

            if articles:
                # Summarize news
                summary = self.claude.summarize_news(articles, self._language)

                return {
                    "type": "news",
                    "response": summary,
                    "data": {
                        "articles": articles[:5]
                    },
                    "language": self._language
                }

        except Exception as e:
            pass

        # Fallback
        return self._handle_general_chat(query)

    def _handle_explanation(self, query: str, intent: dict) -> dict:
        """Handle requests for explanations of concepts."""
        # Use Claude to explain
        response = self.claude.chat(query, language=self._language)

        return {
            "type": "explanation",
            "response": response,
            "data": {},
            "language": self._language
        }

    def _handle_general_chat(self, query: str) -> dict:
        """Handle general conversation."""
        response = self.claude.chat(query, language=self._language)

        return {
            "type": "chat",
            "response": response,
            "data": {},
            "language": self._language
        }

    def _extract_stock_symbol(self, query: str) -> Optional[str]:
        """
        Extract stock symbol from query.

        Args:
            query: User query

        Returns:
            Stock symbol if found
        """
        # Common patterns
        patterns = [
            r'\b([A-Z]{1,5})\b',  # Uppercase 1-5 letters
            r'\$([A-Za-z]{1,5})\b',  # $SYMBOL format
        ]

        # Known company to symbol mapping
        company_map = {
            "tesla": "TSLA",
            "apple": "AAPL",
            "google": "GOOGL",
            "alphabet": "GOOGL",
            "microsoft": "MSFT",
            "amazon": "AMZN",
            "meta": "META",
            "facebook": "META",
            "nvidia": "NVDA",
            "netflix": "NFLX",
            "reliance": "RELIANCE.NS",
            "tcs": "TCS.NS",
            "infosys": "INFY",
        }

        query_lower = query.lower()

        # Check company names first
        for company, symbol in company_map.items():
            if company in query_lower:
                return symbol

        # Try pattern matching
        for pattern in patterns:
            matches = re.findall(pattern, query)
            for match in matches:
                if len(match) >= 2 and match.upper() not in ["THE", "AND", "FOR", "ARE", "HOW", "WHAT", "WHY"]:
                    return match.upper()

        return None

    def get_market_overview(self) -> dict:
        """
        Get market overview with major indices.

        Returns:
            Market overview dictionary
        """
        market_data = self.finance.get_market_summary()

        if self._language == "hi":
            prompt = """In market indices ka summary Hindi mein do:
- S&P 500, Dow Jones, NASDAQ (US markets)
- NIFTY 50, SENSEX (Indian markets)

Batao ki overall market sentiment kaisa hai."""
        else:
            prompt = """Summarize the current market status based on these indices.
Include overall market sentiment."""

        context = "\n".join([
            f"{name}: {data['value']} ({data['change_percent']:+.2f}%)"
            for name, data in market_data.items()
        ])

        summary = self.claude.chat(prompt, context=context, language=self._language)

        return {
            "type": "market_overview",
            "response": summary,
            "data": market_data,
            "language": self._language
        }

    def get_daily_briefing(self) -> dict:
        """
        Get a daily news briefing.

        Returns:
            Daily briefing dictionary
        """
        # Fetch various news
        try:
            finance_news = self.news.get_finance_news()[:3]
        except Exception:
            finance_news = []

        try:
            tech_news = self.news.get_tech_news()[:3]
        except Exception:
            tech_news = []

        # Get market data
        market_data = self.finance.get_market_summary()

        # Build context
        all_news = finance_news + tech_news

        if self._language == "hi":
            prompt = """Aaj ka news briefing Hindi mein do:
1. Market ka haal (indices)
2. Top 3 important news
3. Ek line mein outlook

Short aur crisp rakhein."""
        else:
            prompt = """Provide today's briefing:
1. Market status
2. Top 3 important stories
3. One-line outlook

Keep it concise."""

        context = f"""Market Data:
{chr(10).join([f"{name}: {data['value']} ({data['change_percent']:+.2f}%)" for name, data in market_data.items()])}

News Headlines:
{chr(10).join([f"- {a['title']} ({a['source']})" for a in all_news])}"""

        briefing = self.claude.chat(prompt, context=context, language=self._language)

        return {
            "type": "daily_briefing",
            "response": briefing,
            "data": {
                "market": market_data,
                "news": all_news
            },
            "language": self._language
        }

    def switch_language(self, language: str) -> str:
        """
        Switch the assistant's language.

        Args:
            language: 'en' or 'hi'

        Returns:
            Confirmation message
        """
        self.language = language

        if language == "hi":
            return "Main ab Hindi mein baat karunga. Aap kya jaanna chahte ho?"
        else:
            return "I'll now respond in English. How can I help you?"
