"""Task definitions for the analysis workflow"""
from typing import Dict
import pandas as pd
from .tools import StockTwitsScraper, StockDataFetcher
from .agents import SentimentAgent
from ..shared.telemetry import telemetry, logger


class AnalysisTask:
    """Complete analysis task workflow"""

    def __init__(self):
        """Initialize all components"""
        self.scraper = StockTwitsScraper()
        self.stock_fetcher = StockDataFetcher()
        self.sentiment_agent = SentimentAgent()

    def run_analysis(self, ticker: str, period: str = "7d") -> Dict:
        """
        Run complete analysis for a ticker

        Args:
            ticker: Stock ticker symbol
            period: Stock data period

        Returns:
            Complete analysis results
        """
        logger.info(f"Starting analysis for {ticker}")

        # 1. Scrape social media data
        posts = self.scraper.scrape_ticker(ticker)

        if not posts:
            logger.warning(f"No posts found for {ticker}")
            return {'error': 'No posts found'}

        # 2. Analyze sentiment
        sentiment_df = self.sentiment_agent.analyze_posts(posts)

        # 3. Get stock data
        stock_data = self.stock_fetcher.get_stock_data(ticker, period)

        # 4. Aggregate results
        sentiment_summary = self.sentiment_agent.aggregate_sentiment(sentiment_df)

        # 5. Combine results
        results = {
            'ticker': ticker,
            'timestamp': pd.Timestamp.now().isoformat(),
            'sentiment_summary': sentiment_summary,
            'stock_data': stock_data,
            'posts': sentiment_df.to_dict('records'),
            'top_posts': sentiment_df.nlargest(5, 'score')[
                ['title', 'sentiment_score', 'score', 'source', 'url']
            ].to_dict('records')
        }

        # Track telemetry
        telemetry.track_analysis(ticker, len(posts))

        logger.info(f"Analysis completed for {ticker}")
        return results
