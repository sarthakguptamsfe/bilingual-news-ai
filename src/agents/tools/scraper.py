"""StockTwits scraping tool - free, no API key required"""
import requests
from datetime import datetime
from typing import List, Dict
from ...shared.config import config
from ...shared.telemetry import logger


class StockTwitsScraper:
    """Scrape StockTwits for stock sentiment data"""

    BASE_URL = "https://api.stocktwits.com/api/2"

    def __init__(self):
        """Initialize StockTwits scraper"""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'MarketSentimentAnalyzer/1.0'
        })
        logger.info("StockTwits scraper initialized")

    def scrape_ticker(self, ticker: str, limit: int = None) -> List[Dict]:
        """
        Scrape messages for a stock ticker from StockTwits

        Args:
            ticker: Stock ticker symbol (e.g., 'TSLA')
            limit: Max messages to fetch (up to 30 per request)

        Returns:
            List of message dictionaries
        """
        if limit is None:
            limit = config.MAX_POSTS_PER_REQUEST

        all_messages = []
        max_id = None

        while len(all_messages) < limit:
            try:
                url = f"{self.BASE_URL}/streams/symbol/{ticker}.json"
                params = {}
                if max_id:
                    params['max'] = max_id

                response = self.session.get(url, params=params, timeout=10)

                if response.status_code == 404:
                    logger.warning(f"Ticker {ticker} not found on StockTwits")
                    break
                elif response.status_code == 429:
                    logger.warning("StockTwits rate limit hit")
                    break
                elif response.status_code != 200:
                    logger.error(f"StockTwits API error: {response.status_code}")
                    break

                data = response.json()
                messages = data.get('messages', [])

                if not messages:
                    break

                for msg in messages:
                    sentiment_data = msg.get('entities', {}).get('sentiment', None)
                    user_sentiment = None
                    if sentiment_data:
                        user_sentiment = sentiment_data.get('basic', None)

                    all_messages.append({
                        'id': msg.get('id'),
                        'date': datetime.strptime(
                            msg['created_at'], '%Y-%m-%dT%H:%M:%SZ'
                        ) if msg.get('created_at') else datetime.now(),
                        'title': msg.get('body', '')[:100],
                        'text': msg.get('body', ''),
                        'score': msg.get('likes', {}).get('total', 0) if msg.get('likes') else 0,
                        'comments': msg.get('conversation', {}).get('replies', 0) if msg.get('conversation') else 0,
                        'source': 'stocktwits',
                        'url': f"https://stocktwits.com/symbol/{ticker}",
                        'author': msg.get('user', {}).get('username', 'unknown'),
                        'user_sentiment': user_sentiment,  # 'Bullish' or 'Bearish' (user-tagged)
                    })

                # Get max_id for pagination
                max_id = messages[-1].get('id')

                if len(messages) < 30:
                    break

            except Exception as e:
                logger.error(f"Error scraping StockTwits for {ticker}: {e}")
                break

        logger.info(f"Total messages scraped for {ticker}: {len(all_messages)}")
        return all_messages[:limit]

    def get_trending(self) -> List[Dict]:
        """
        Get trending stock symbols on StockTwits

        Returns:
            List of trending symbol dictionaries
        """
        try:
            url = f"{self.BASE_URL}/trending/symbols.json"
            response = self.session.get(url, timeout=10)

            if response.status_code != 200:
                logger.error(f"Error fetching trending: {response.status_code}")
                return []

            data = response.json()
            symbols = data.get('symbols', [])

            return [
                {
                    'symbol': s.get('symbol'),
                    'title': s.get('title'),
                    'watchlist_count': s.get('watchlist_count', 0),
                }
                for s in symbols
            ]

        except Exception as e:
            logger.error(f"Error fetching trending symbols: {e}")
            return []
