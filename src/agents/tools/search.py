"""Stock data retrieval tool"""
import yfinance as yf
from typing import Dict
from ...shared.telemetry import logger


class StockDataFetcher:
    """Fetch stock market data"""

    def get_stock_data(self, ticker: str, period: str = "7d") -> Dict:
        """
        Get stock price data

        Args:
            ticker: Stock ticker symbol
            period: Time period (e.g., '1d', '7d', '1mo')

        Returns:
            Dictionary with stock data
        """
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period=period)
            info = stock.info

            if hist.empty:
                raise ValueError(f"No data found for ticker {ticker}")

            data = {
                'ticker': ticker,
                'current_price': hist['Close'].iloc[-1],
                'open_price': hist['Open'].iloc[0],
                'high': hist['High'].max(),
                'low': hist['Low'].min(),
                'volume': hist['Volume'].sum(),
                'price_change': hist['Close'].iloc[-1] - hist['Close'].iloc[0],
                'price_change_pct': ((hist['Close'].iloc[-1] - hist['Close'].iloc[0]) / hist['Close'].iloc[0]) * 100,
                'company_name': info.get('longName', ticker),
                'sector': info.get('sector', 'Unknown'),
                'history': hist.to_dict('records')
            }

            logger.info(f"Fetched stock data for {ticker}")
            return data

        except Exception as e:
            logger.error(f"Error fetching stock data for {ticker}: {e}")
            return None
