"""
Configuration management for Bilingual News AI.
Loads environment variables and provides typed settings.
"""

import os
from typing import Literal, Dict, List
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # API Keys
    anthropic_api_key: str = Field(default="", alias="ANTHROPIC_API_KEY")
    deepgram_api_key: str = Field(default="", alias="DEEPGRAM_API_KEY")
    elevenlabs_api_key: str = Field(default="", alias="ELEVENLABS_API_KEY")
    elevenlabs_hindi_voice_id: str = Field(default="", alias="ELEVENLABS_HINDI_VOICE_ID")
    elevenlabs_english_voice_id: str = Field(
        default="21m00Tcm4TlvDq8ikWAM",  # Rachel voice
        alias="ELEVENLABS_ENGLISH_VOICE_ID"
    )
    news_api_key: str = Field(default="", alias="NEWS_API_KEY")
    alpha_vantage_api_key: str = Field(default="", alias="ALPHA_VANTAGE_API_KEY")

    # Google TTS (alternative)
    google_tts_enabled: bool = Field(default=False, alias="GOOGLE_TTS_ENABLED")
    google_application_credentials: str = Field(
        default="",
        alias="GOOGLE_APPLICATION_CREDENTIALS"
    )

    # App Settings
    default_language: Literal["en", "hi"] = Field(default="en", alias="DEFAULT_LANGUAGE")
    debug: bool = Field(default=False, alias="DEBUG")

    # Voice Settings
    voice_enabled: bool = Field(default=True, alias="VOICE_ENABLED")
    auto_play_response: bool = Field(default=True, alias="AUTO_PLAY_RESPONSE")

    # News Settings
    news_refresh_interval: int = Field(default=300, alias="NEWS_REFRESH_INTERVAL")
    max_articles_per_query: int = Field(default=5, alias="MAX_ARTICLES_PER_QUERY")

    # User Settings
    default_knowledge_level: Literal["beginner", "intermediate", "advanced"] = Field(
        default="beginner",
        alias="DEFAULT_KNOWLEDGE_LEVEL"
    )

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

    def validate_required_keys(self) -> Dict[str, bool]:
        """Check which required API keys are configured."""
        return {
            "anthropic": bool(self.anthropic_api_key),
            "deepgram": bool(self.deepgram_api_key),
            "elevenlabs": bool(self.elevenlabs_api_key) or self.google_tts_enabled,
            "newsapi": bool(self.news_api_key),
        }

    def is_ready(self) -> bool:
        """Check if all required APIs are configured."""
        checks = self.validate_required_keys()
        return all(checks.values())

    def get_missing_keys(self) -> List[str]:
        """Get list of missing required API keys."""
        checks = self.validate_required_keys()
        return [key for key, valid in checks.items() if not valid]


# Global settings instance
settings = Settings()


# Language configurations
LANGUAGE_CONFIG = {
    "en": {
        "name": "English",
        "deepgram_model": "nova-2",
        "deepgram_language": "en",
        "elevenlabs_voice_id": settings.elevenlabs_english_voice_id,
        "google_voice": "en-US-Neural2-J",
        "greeting": "Hello! How can I help you today?",
        "error_message": "I'm sorry, I encountered an error. Please try again.",
    },
    "hi": {
        "name": "Hindi",
        "deepgram_model": "nova-2",
        "deepgram_language": "hi",
        "elevenlabs_voice_id": settings.elevenlabs_hindi_voice_id,
        "google_voice": "hi-IN-Neural2-A",
        "greeting": "Namaste! Main aapki kaise madad kar sakta hoon?",
        "error_message": "Maaf kijiye, kuch gadbad ho gayi. Kripya dobara try karein.",
    }
}


# News categories
NEWS_CATEGORIES = {
    "finance": {
        "en": ["business", "economy", "stocks", "markets"],
        "hi": ["व्यापार", "अर्थव्यवस्था", "शेयर बाजार"],
        "keywords": ["stock", "market", "economy", "finance", "investment", "trading"]
    },
    "tech": {
        "en": ["technology", "AI", "startups", "software"],
        "hi": ["प्रौद्योगिकी", "तकनीक", "स्टार्टअप"],
        "keywords": ["tech", "AI", "software", "startup", "innovation", "app"]
    }
}


# Claude model configuration
CLAUDE_CONFIG = {
    "model": "claude-sonnet-4-20250514",
    "max_tokens": 1024,
    "temperature": 0.7,
}
