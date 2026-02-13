"""Configuration management for market sentiment analyzer"""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Sentiment analyzer configuration"""

    # News API (optional)
    NEWS_API_KEY = os.getenv("NEWS_API_KEY")

    # Database
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./sentiment.db")

    # API
    API_HOST = os.getenv("API_HOST", "0.0.0.0")
    API_PORT = int(os.getenv("API_PORT", 8000))

    # StockTwits settings (no API key needed)
    MAX_POSTS_PER_REQUEST = 50

    # Sentiment thresholds
    SENTIMENT_THRESHOLD_POSITIVE = 0.05
    SENTIMENT_THRESHOLD_NEGATIVE = -0.05


config = Config()
