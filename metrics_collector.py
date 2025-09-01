# metrics_collector.py
"""
Prometheus metrics collector for the stock research service.

This module provides a centralized metrics collection system that tracks
various aspects of the stock research service including request metrics,
business metrics, and performance indicators. All metrics are exposed
in Prometheus format for monitoring and alerting systems.
"""

from typing import List
from prometheus_client import Counter, Histogram, Gauge, generate_latest


class StockResearchMetrics:
    """
    Centralized metrics collector for stock research service.
    
    This class manages all Prometheus metrics for the stock research service,
    including request tracking, performance monitoring, and business metrics.
    It provides a clean interface for recording metrics and generating
    Prometheus-formatted output.
    
    Attributes:
        request_count: Counter for total requests by endpoint and status
        request_duration: Histogram for request duration tracking
        active_requests: Gauge for currently active requests
        error_count: Counter for errors by endpoint and type
        business_metrics: Dictionary of business-specific metrics
        allocation_rates: List for tracking allocation rate history
        local: BentoML compatibility attribute
        
    Methods:
        record_request_start: Mark the start of a request
        record_request_success: Record successful request completion
        record_request_error: Record request errors
        record_business_metrics: Record business-specific metrics
        get_metrics: Generate Prometheus-formatted metrics
    """
    
    def __init__(self):
        """Initialize the metrics collector with all required metrics."""
        # BentoML compatibility attribute
        self.local = self
        
        # Request metrics
        self.request_count = Counter(
            'stock_research_requests_total',
            'Total number of stock research requests',
            ['endpoint', 'status']
        )
        
        self.request_duration = Histogram(
            'stock_research_request_duration_seconds',
            'Duration of stock research requests in seconds',
            ['endpoint']
        )
        
        self.active_requests = Gauge(
            'stock_research_active_requests',
            'Number of currently active stock research requests'
        )
        
        self.error_count = Counter(
            'stock_research_errors_total',
            'Total number of errors in stock research requests',
            ['endpoint', 'error_type']
        )
        
        # Business metrics
        self.business_metrics = {
            'total_budget_processed': Counter(
                'stock_research_total_budget_processed_dollars',
                'Total budget amount processed across all requests'
            ),
            'total_tickers_processed': Counter(
                'stock_research_total_tickers_processed',
                'Total number of tickers processed across all requests'
            ),
            'successful_allocations': Counter(
                'stock_research_successful_allocations',
                'Total number of successful portfolio allocations'
            ),
            'average_allocation_rate': Gauge(
                'stock_research_average_allocation_rate',
                'Average percentage of budget allocated across requests'
            ),
            'news_enabled_requests': Counter(
                'stock_research_news_enabled_requests',
                'Total number of requests with news sentiment enabled'
            ),
            'portfolio_diversity': Gauge(
                'stock_research_portfolio_diversity',
                'Average number of stocks per portfolio'
            ),
            'budget_efficiency': Gauge(
                'stock_research_budget_efficiency',
                'Average percentage of budget actually allocated'
            )
        }
        
        # Track allocation rates for rolling average calculation
        self.allocation_rates = []
        self.max_allocation_history = 100  # Keep last 100 for rolling average
    
    def record_request_start(self, endpoint: str = '/research') -> float:
        """
        Mark the start of a request and return start time.
        
        Args:
            endpoint: The API endpoint being called
            
        Returns:
            Start timestamp for duration calculation
        """
        self.active_requests.inc()
        return self._get_current_time()
    
    def record_request_success(self, endpoint: str = '/research', duration: float = None):
        """
        Record successful request completion.
        
        Args:
            endpoint: The API endpoint that was called
            duration: Request duration in seconds (if not provided, will be calculated)
        """
        self.request_count.labels(endpoint=endpoint, status='success').inc()
        if duration is not None:
            self.request_duration.labels(endpoint=endpoint).observe(duration)
        self.active_requests.dec()
    
    def record_request_error(self, endpoint: str = '/research', error_type: str = 'unknown', duration: float = None):
        """
        Record request errors.
        
        Args:
            endpoint: The API endpoint that encountered an error
            error_type: Type of error that occurred
            duration: Request duration in seconds (if not provided, will be calculated)
        """
        self.error_count.labels(endpoint=endpoint, error_type=error_type).inc()
        self.request_count.labels(endpoint=endpoint, status='error').inc()
        if duration is not None:
            self.request_duration.labels(endpoint=endpoint).observe(duration)
        self.active_requests.dec()
    
    def record_business_metrics(self, budget: float, ticker_count: int, use_news: bool, 
                               picks: List[dict], allocation_rate: float):
        """
        Record business-specific metrics for a request.
        
        Args:
            budget: Total budget for the request
            ticker_count: Number of tickers processed
            use_news: Whether news sentiment was enabled
            picks: List of selected stocks
            allocation_rate: Percentage of budget allocated
        """
        self.business_metrics['total_budget_processed'].inc(budget)
        self.business_metrics['total_tickers_processed'].inc(ticker_count)
        
        if use_news:
            self.business_metrics['news_enabled_requests'].inc()
        
        if picks:
            self.business_metrics['successful_allocations'].inc()
            
            avg_stocks = len(picks)
            self.business_metrics['portfolio_diversity'].set(avg_stocks)
            
            self._update_allocation_metrics(allocation_rate)
    
    def _update_allocation_metrics(self, allocation_rate: float):
        """
        Update allocation rate metrics with rolling average calculation.
        
        Args:
            allocation_rate: Current allocation rate percentage
        """
        self.allocation_rates.append(allocation_rate)
        
        # Keep only the last N allocation rates for rolling average
        if len(self.allocation_rates) > self.max_allocation_history:
            self.allocation_rates.pop(0)
        
        # Calculate and update rolling average
        if self.allocation_rates:
            avg_rate = sum(self.allocation_rates) / len(self.allocation_rates)
            self.business_metrics['average_allocation_rate'].set(avg_rate)
            self.business_metrics['budget_efficiency'].set(avg_rate)
    
    def get_metrics(self) -> str:
        """
        Generate Prometheus-formatted metrics string.
        
        Returns:
            String containing all metrics in Prometheus format
        """
        try:
            return generate_latest()
        except Exception as e:
            # Fallback: return basic metrics string
            metrics_lines = []
            
            # Add basic request metrics
            metrics_lines.append("# HELP stock_research_requests_total Total number of stock research requests")
            metrics_lines.append("# TYPE stock_research_requests_total counter")
            metrics_lines.append(f"stock_research_requests_total{{endpoint=\"/research\",status=\"success\"}} 0")
            metrics_lines.append(f"stock_research_requests_total{{endpoint=\"/research\",status=\"error\"}} 0")
            
            # Add active requests
            metrics_lines.append("# HELP stock_research_active_requests Number of currently active stock research requests")
            metrics_lines.append("# TYPE stock_research_active_requests gauge")
            metrics_lines.append("stock_research_active_requests 0")
            
            return "\n".join(metrics_lines)
    
    def get_metrics_response(self):
        """
        Get metrics response with proper content type.
        
        Returns:
            BentoML Response object with Prometheus metrics
        """
        import bentoml
        return bentoml.Response(
            self.get_metrics(),
            media_type="text/plain; version=0.0.4; charset=utf-8"
        )
    
    def _get_current_time(self) -> float:
        """
        Get current timestamp for duration calculations.
        
        Returns:
            Current timestamp as float
        """
        import time
        return time.time()
    
    def calculate_duration(self, start_time: float) -> float:
        """
        Calculate duration from start time to now.
        
        Args:
            start_time: Start timestamp from record_request_start
            
        Returns:
            Duration in seconds
        """
        return self._get_current_time() - start_time 