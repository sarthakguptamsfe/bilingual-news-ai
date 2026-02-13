"""
Financial data fetching using yfinance (free, no API key needed).
"""

import yfinance as yf
from typing import Optional, List, Dict
from datetime import datetime, timedelta


class FinancialData:
    """
    Fetches real-time and historical financial data.
    Uses yfinance which is completely free.
    """

    def get_stock_quote(self, symbol: str) -> dict:
        """
        Get current stock quote.

        Args:
            symbol: Stock symbol (e.g., TSLA, AAPL)

        Returns:
            Dictionary with stock information
        """
        try:
            ticker = yf.Ticker(symbol.upper())
            info = ticker.info

            # Get current price data
            hist = ticker.history(period="1d")
            current_price = hist["Close"].iloc[-1] if not hist.empty else info.get("regularMarketPrice", 0)

            return {
                "symbol": symbol.upper(),
                "name": info.get("longName", info.get("shortName", symbol)),
                "price": round(current_price, 2),
                "currency": info.get("currency", "USD"),
                "change": info.get("regularMarketChange", 0),
                "change_percent": info.get("regularMarketChangePercent", 0),
                "market_cap": info.get("marketCap", 0),
                "pe_ratio": info.get("trailingPE", None),
                "volume": info.get("regularMarketVolume", 0),
                "high_52week": info.get("fiftyTwoWeekHigh", 0),
                "low_52week": info.get("fiftyTwoWeekLow", 0),
                "sector": info.get("sector", "Unknown"),
                "industry": info.get("industry", "Unknown"),
            }
        except Exception as e:
            return {
                "symbol": symbol.upper(),
                "error": str(e),
            }

    def get_stock_history(
        self,
        symbol: str,
        period: str = "1mo",
        interval: str = "1d"
    ) -> List[Dict]:
        """
        Get historical stock data.

        Args:
            symbol: Stock symbol
            period: Time period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            interval: Data interval (1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo)

        Returns:
            List of historical data points
        """
        try:
            ticker = yf.Ticker(symbol.upper())
            hist = ticker.history(period=period, interval=interval)

            data = []
            for date, row in hist.iterrows():
                data.append({
                    "date": date.strftime("%Y-%m-%d %H:%M") if hasattr(date, "strftime") else str(date),
                    "open": round(row["Open"], 2),
                    "high": round(row["High"], 2),
                    "low": round(row["Low"], 2),
                    "close": round(row["Close"], 2),
                    "volume": int(row["Volume"]),
                })

            return data
        except Exception as e:
            return [{"error": str(e)}]

    def get_market_summary(self) -> dict:
        """
        Get summary of major market indices.

        Returns:
            Dictionary with major index data
        """
        indices = {
            "^GSPC": "S&P 500",
            "^DJI": "Dow Jones",
            "^IXIC": "NASDAQ",
            "^NSEI": "NIFTY 50",
            "^BSESN": "SENSEX",
        }

        summary = {}
        for symbol, name in indices.items():
            try:
                ticker = yf.Ticker(symbol)
                hist = ticker.history(period="2d")

                if len(hist) >= 2:
                    current = hist["Close"].iloc[-1]
                    previous = hist["Close"].iloc[-2]
                    change = current - previous
                    change_pct = (change / previous) * 100

                    summary[name] = {
                        "value": round(current, 2),
                        "change": round(change, 2),
                        "change_percent": round(change_pct, 2),
                    }
            except Exception:
                continue

        return summary

    def get_company_info(self, symbol: str) -> dict:
        """
        Get detailed company information.

        Args:
            symbol: Stock symbol

        Returns:
            Company information dictionary
        """
        try:
            ticker = yf.Ticker(symbol.upper())
            info = ticker.info

            return {
                "symbol": symbol.upper(),
                "name": info.get("longName", ""),
                "description": info.get("longBusinessSummary", ""),
                "website": info.get("website", ""),
                "sector": info.get("sector", ""),
                "industry": info.get("industry", ""),
                "employees": info.get("fullTimeEmployees", 0),
                "country": info.get("country", ""),
                "ceo": info.get("companyOfficers", [{}])[0].get("name", "") if info.get("companyOfficers") else "",
            }
        except Exception as e:
            return {"symbol": symbol.upper(), "error": str(e)}

    def explain_metric(self, metric: str, value: float, language: str = "en") -> str:
        """
        Explain a financial metric in simple terms.

        Args:
            metric: Metric name (pe_ratio, market_cap, etc.)
            value: The value to explain
            language: 'en' or 'hi'

        Returns:
            Simple explanation string
        """
        explanations = {
            "pe_ratio": {
                "en": f"P/E Ratio of {value:.1f} means investors pay ${value:.1f} for every $1 of company earnings. "
                      f"{'High P/E (>30) suggests high growth expectations.' if value > 30 else 'Moderate P/E suggests fair valuation.' if value > 15 else 'Low P/E might indicate undervaluation or problems.'}",
                "hi": f"P/E Ratio {value:.1f} ka matlab hai ki investors company ki har $1 ki earnings ke liye ${value:.1f} pay kar rahe hain. "
                      f"{'Zyada P/E (>30) matlab high growth ki umeed hai.' if value > 30 else 'Normal P/E matlab fair valuation hai.' if value > 15 else 'Kam P/E matlab undervalued ya problems ho sakti hain.'}"
            },
            "market_cap": {
                "en": self._format_market_cap_en(value),
                "hi": self._format_market_cap_hi(value),
            }
        }

        if metric in explanations:
            return explanations[metric].get(language, explanations[metric]["en"])

        return f"{metric}: {value}"

    def _format_market_cap_en(self, value: float) -> str:
        """Format market cap explanation in English."""
        if value >= 1e12:
            formatted = f"${value/1e12:.1f} trillion"
            category = "mega-cap (very large)"
        elif value >= 1e11:
            formatted = f"${value/1e9:.0f} billion"
            category = "large-cap"
        elif value >= 1e10:
            formatted = f"${value/1e9:.1f} billion"
            category = "mid-cap"
        else:
            formatted = f"${value/1e9:.2f} billion"
            category = "small-cap"

        return f"Market cap is {formatted}, making it a {category} company."

    def _format_market_cap_hi(self, value: float) -> str:
        """Format market cap explanation in Hindi."""
        if value >= 1e12:
            formatted = f"${value/1e12:.1f} trillion"
            category = "bahut badi company"
        elif value >= 1e11:
            formatted = f"${value/1e9:.0f} billion"
            category = "badi company"
        elif value >= 1e10:
            formatted = f"${value/1e9:.1f} billion"
            category = "medium size company"
        else:
            formatted = f"${value/1e9:.2f} billion"
            category = "chhoti company"

        return f"Market cap {formatted} hai, matlab ye ek {category} hai."


def get_quick_quote(symbol: str) -> str:
    """
    Quick function to get stock quote as formatted string.

    Args:
        symbol: Stock symbol

    Returns:
        Formatted quote string
    """
    fd = FinancialData()
    quote = fd.get_stock_quote(symbol)

    if "error" in quote:
        return f"Could not fetch data for {symbol}: {quote['error']}"

    direction = "up" if quote["change"] >= 0 else "down"
    return (
        f"{quote['name']} ({quote['symbol']}): ${quote['price']:.2f} "
        f"({direction} {abs(quote['change_percent']):.2f}%)"
    )
