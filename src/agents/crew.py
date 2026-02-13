"""Crew orchestration for multi-ticker analysis"""
from typing import List, Dict
from .tasks import AnalysisTask
from concurrent.futures import ThreadPoolExecutor, as_completed
from ..shared.telemetry import logger


class AnalysisCrew:
    """Orchestrate analysis for multiple tickers"""

    def __init__(self):
        """Initialize crew"""
        self.task = AnalysisTask()

    def analyze_multiple(self, tickers: List[str], period: str = "7d") -> Dict[str, Dict]:
        """
        Analyze multiple tickers in parallel

        Args:
            tickers: List of ticker symbols
            period: Stock data period

        Returns:
            Dictionary mapping tickers to their analysis results
        """
        logger.info(f"Starting multi-ticker analysis for {len(tickers)} tickers")

        results = {}

        with ThreadPoolExecutor(max_workers=3) as executor:
            future_to_ticker = {
                executor.submit(self.task.run_analysis, ticker, period): ticker
                for ticker in tickers
            }

            for future in as_completed(future_to_ticker):
                ticker = future_to_ticker[future]
                try:
                    results[ticker] = future.result()
                except Exception as e:
                    logger.error(f"Error analyzing {ticker}: {e}")
                    results[ticker] = {'error': str(e)}

        logger.info("Completed multi-ticker analysis")
        return results
