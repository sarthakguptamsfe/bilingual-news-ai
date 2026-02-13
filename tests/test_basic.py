"""
Basic tests for Bilingual News AI components.
"""

import pytest
import os
from unittest.mock import Mock, patch


class TestConfig:
    """Test configuration loading."""

    def test_language_config_exists(self):
        """Test that language configs are defined."""
        from src.config import LANGUAGE_CONFIG

        assert "en" in LANGUAGE_CONFIG
        assert "hi" in LANGUAGE_CONFIG
        assert LANGUAGE_CONFIG["en"]["name"] == "English"
        assert LANGUAGE_CONFIG["hi"]["name"] == "Hindi"

    def test_news_categories_exist(self):
        """Test that news categories are defined."""
        from src.config import NEWS_CATEGORIES

        assert "finance" in NEWS_CATEGORIES
        assert "tech" in NEWS_CATEGORIES


class TestFinancialData:
    """Test financial data fetching."""

    def test_stock_quote_format(self):
        """Test stock quote returns expected format."""
        from src.news.financial import FinancialData

        fd = FinancialData()
        quote = fd.get_stock_quote("AAPL")

        assert "symbol" in quote
        assert quote["symbol"] == "AAPL"

        # May have error or data
        if "error" not in quote:
            assert "price" in quote
            assert "name" in quote

    def test_invalid_symbol(self):
        """Test handling of invalid stock symbol."""
        from src.news.financial import FinancialData

        fd = FinancialData()
        quote = fd.get_stock_quote("INVALIDXYZ123")

        assert "symbol" in quote
        # Should either have error or empty data


class TestConversation:
    """Test conversation management."""

    def test_add_messages(self):
        """Test adding messages to conversation."""
        from src.core.conversation import ConversationManager

        cm = ConversationManager()
        cm.add_user_message("Hello", "en")
        cm.add_assistant_message("Hi there!", "en")

        history = cm.get_history()
        assert len(history) == 2
        assert history[0].role == "user"
        assert history[1].role == "assistant"

    def test_history_limit(self):
        """Test conversation history limit."""
        from src.core.conversation import ConversationManager

        cm = ConversationManager(max_history=5)

        for i in range(10):
            cm.add_user_message(f"Message {i}", "en")

        history = cm.get_history()
        assert len(history) == 5

    def test_context_string(self):
        """Test context string generation."""
        from src.core.conversation import ConversationManager

        cm = ConversationManager()
        cm.add_user_message("What is P/E ratio?", "en")
        cm.add_assistant_message("P/E ratio means...", "en")

        context = cm.get_context_string()
        assert "User:" in context
        assert "Assistant:" in context


class TestUserProfile:
    """Test user profile functionality."""

    def test_profile_creation(self):
        """Test creating a user profile."""
        from src.core.user_profile import UserProfile

        profile = UserProfile()
        assert profile.preferred_language == "en"
        assert profile.knowledge_level == "beginner"

    def test_watchlist(self):
        """Test watchlist functionality."""
        from src.core.user_profile import UserProfile

        profile = UserProfile()
        profile.add_watched_stock("TSLA")
        profile.add_watched_stock("AAPL")

        assert "TSLA" in profile.watched_stocks
        assert "AAPL" in profile.watched_stocks

        profile.remove_watched_stock("TSLA")
        assert "TSLA" not in profile.watched_stocks

    def test_term_tracking(self):
        """Test term knowledge tracking."""
        from src.core.user_profile import UserProfile

        profile = UserProfile()
        profile.mark_term_unknown("pe ratio")
        assert profile.needs_explanation("pe ratio")

        profile.mark_term_known("pe ratio")
        assert not profile.needs_explanation("pe ratio")

    def test_serialization(self):
        """Test profile serialization."""
        from src.core.user_profile import UserProfile

        profile = UserProfile()
        profile.preferred_language = "hi"
        profile.add_watched_stock("GOOGL")

        data = profile.to_dict()
        restored = UserProfile.from_dict(data)

        assert restored.preferred_language == "hi"
        assert "GOOGL" in restored.watched_stocks


class TestIntegration:
    """Integration tests (require API keys)."""

    @pytest.mark.skipif(
        not os.getenv("ANTHROPIC_API_KEY"),
        reason="Anthropic API key not configured"
    )
    def test_claude_client_chat(self):
        """Test Claude client basic chat."""
        from src.ai.claude_client import ClaudeClient

        client = ClaudeClient()
        response = client.chat("Say hello in one word")

        assert isinstance(response, str)
        assert len(response) > 0

    @pytest.mark.skipif(
        not os.getenv("NEWS_API_KEY"),
        reason="NewsAPI key not configured"
    )
    def test_news_fetcher(self):
        """Test news fetching."""
        from src.news.fetcher import NewsFetcher

        fetcher = NewsFetcher()
        articles = fetcher.get_top_headlines(category="business", limit=2)

        assert isinstance(articles, list)
        if articles:
            assert "title" in articles[0]
            assert "source" in articles[0]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
