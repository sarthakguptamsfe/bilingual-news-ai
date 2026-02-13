"""Sentiment analysis agents"""
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from typing import List, Dict
import pandas as pd
from ..shared.config import config
from ..shared.telemetry import logger


class SentimentAgent:
    """Agent for sentiment analysis"""

    def __init__(self):
        """Initialize sentiment analyzer"""
        self.analyzer = SentimentIntensityAnalyzer()
        logger.info("Sentiment agent initialized")

    def analyze_posts(self, posts: List[Dict]) -> pd.DataFrame:
        """
        Analyze sentiment of posts

        Args:
            posts: List of post dictionaries

        Returns:
            DataFrame with sentiment scores
        """
        df = pd.DataFrame(posts)

        if df.empty:
            return df

        # Combine title and text
        df['full_text'] = df['title'] + ' ' + df['text'].fillna('')

        # Calculate sentiment scores
        sentiments = []
        for text in df['full_text']:
            scores = self.analyzer.polarity_scores(text)
            sentiments.append({
                'sentiment_score': scores['compound'],
                'positive': scores['pos'],
                'negative': scores['neg'],
                'neutral': scores['neu']
            })

        sentiment_df = pd.DataFrame(sentiments)
        df = pd.concat([df, sentiment_df], axis=1)

        # Classify sentiment
        df['sentiment'] = df['sentiment_score'].apply(self._classify_sentiment)

        logger.info(f"Analyzed sentiment for {len(df)} posts")
        return df

    def _classify_sentiment(self, score: float) -> str:
        """Classify sentiment based on score"""
        if score > config.SENTIMENT_THRESHOLD_POSITIVE:
            return 'Positive'
        elif score < config.SENTIMENT_THRESHOLD_NEGATIVE:
            return 'Negative'
        else:
            return 'Neutral'

    def aggregate_sentiment(self, df: pd.DataFrame) -> Dict:
        """
        Aggregate sentiment statistics

        Args:
            df: DataFrame with sentiment analysis

        Returns:
            Dictionary with aggregated metrics
        """
        if df.empty:
            return {}

        return {
            'average_sentiment': float(df['sentiment_score'].mean()),
            'positive_count': int((df['sentiment'] == 'Positive').sum()),
            'negative_count': int((df['sentiment'] == 'Negative').sum()),
            'neutral_count': int((df['sentiment'] == 'Neutral').sum()),
            'total_posts': len(df),
            'positive_pct': float((df['sentiment'] == 'Positive').sum() / len(df) * 100),
            'negative_pct': float((df['sentiment'] == 'Negative').sum() / len(df) * 100),
            'total_engagement': int(df['score'].sum()),
            'avg_engagement': float(df['score'].mean())
        }
