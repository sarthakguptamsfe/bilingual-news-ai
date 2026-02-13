"""Telemetry and logging utilities"""
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


class TelemetryTracker:
    """Track analysis metrics"""

    def __init__(self):
        self.metrics = {
            'total_analyses': 0,
            'total_posts_analyzed': 0,
            'last_analysis_time': None
        }

    def track_analysis(self, ticker: str, posts_count: int):
        """Record an analysis event"""
        self.metrics['total_analyses'] += 1
        self.metrics['total_posts_analyzed'] += posts_count
        self.metrics['last_analysis_time'] = datetime.now()

        logger.info(f"Analysis completed for {ticker}: {posts_count} posts")

    def get_metrics(self):
        """Get current metrics"""
        return self.metrics


telemetry = TelemetryTracker()
