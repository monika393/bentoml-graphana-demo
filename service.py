# service.py
"""
BentoML service for stock research and portfolio optimization.

This module provides a REST API service that wraps the LangGraph-based investment
analysis pipeline. It exposes the stock research functionality through a web
interface, allowing clients to submit investment parameters and receive portfolio
recommendations with detailed analysis.

The service uses BentoML for model serving and Pydantic for input validation,
ensuring robust API endpoints with proper error handling and type safety.
"""

from typing import List, Dict, Any
import time
import bentoml
from pydantic import BaseModel, Field
from metrics_collector import StockResearchMetrics
from graph import build_graph


class ResearchInput(BaseModel):
    """
    Input model for stock research requests.
    
    This Pydantic model defines the structure and validation rules for
    investment research requests. All fields are validated to ensure
    reasonable investment parameters and prevent invalid requests.
    
    Attributes:
        budget: Total available investment budget (must be positive)
        tickers: List of stock ticker symbols to evaluate (minimum 1 ticker)
        k: Number of stocks to select for portfolio (1-10 range)
        use_news: Flag to enable/disable news sentiment analysis
        news_days: Number of days to look back for news headlines (1-60 range)
        good_news_threshold: VADER sentiment threshold for positive news boost
        news_boost: Multiplicative boost factor for positive sentiment stocks
    """
    budget: float = Field(..., gt=0, description="Total budget in account currency")
    tickers: List[str] = Field(..., min_length=1, description="Universe to evaluate")
    k: int = Field(3, ge=1, le=10, description="Number of picks")
    use_news: bool = Field(True, description="Use news-aware scoring")
    news_days: int = Field(14, ge=1, le=60, description="Lookback window for headlines")
    good_news_threshold: float = Field(0.25, description="VADER compound threshold to count as good news")
    news_boost: float = Field(0.25, ge=0.0, le=1.0, description="Relative score boost for good-news names")


class ResearchOutput(BaseModel):
    """
    Output model for stock research responses.
    
    This Pydantic model defines the structure of the research response,
    providing portfolio recommendations and analysis results to clients.
    
    Attributes:
        picks: List of selected stocks with detailed investment information
        unallocated_budget: Remaining budget after portfolio allocation
        notes: Human-readable explanation of the analysis methodology
    """
    picks: List[Dict[str, Any]]
    unallocated_budget: float
    notes: str


@bentoml.service(name="stock-researcher", traffic={"timeout": 90})
class StockResearchService:
    """
    BentoML service for stock research and portfolio optimization.
    
    This service wraps the LangGraph-based investment analysis pipeline
    and exposes it through a REST API. It handles investment research
    requests, processes them through the graph pipeline, and returns
    portfolio recommendations with detailed analysis.
    
    The service is designed for production use with:
    - 90-second timeout for research operations
    - Prometheus metrics for monitoring and alerting
    - Input validation using Pydantic models
    - Error handling and graceful degradation
    - Stateless operation for scalability
    
    Attributes:
        graph: Compiled LangGraph instance for investment analysis
        metrics: StockResearchMetrics instance for monitoring
        
    Methods:
        research: Main API endpoint for stock research requests
        metrics: Prometheus metrics endpoint
    """
    
    def __init__(self):
        """
        Initialize the StockResearchService.
        
        Creates and compiles the LangGraph for investment analysis.
        Initializes the metrics collector for monitoring and observability.
        """
        self.graph = build_graph()
        self.metrics = StockResearchMetrics()

    @bentoml.api(route="/research")
    def research(self, inp: ResearchInput) -> ResearchOutput:
        """
        Main API endpoint for stock research and portfolio optimization.
        
        This endpoint processes investment research requests by:
        1. Validating input parameters using Pydantic models
        2. Converting input to graph state format
        3. Executing the investment analysis pipeline
        4. Calculating portfolio allocation and costs
        5. Returning structured response with recommendations
        
        Args:
            inp: Validated research input containing investment parameters
                - budget: Available investment capital
                - tickers: Stock universe to evaluate
                - k: Number of stocks to select
                - use_news: Enable news sentiment analysis
                - news_days: News lookback period
                - good_news_threshold: Sentiment boost threshold
                - news_boost: Sentiment boost multiplier
                
        Returns:
            ResearchOutput containing:
                - picks: List of selected stocks with quantities, prices, and metrics
                - unallocated_budget: Remaining budget after allocation
                - notes: Explanation of analysis methodology
                
        Processing Flow:
            1. Input Validation: Pydantic ensures all parameters are valid
            2. State Preparation: Convert input to graph-compatible format
            3. Graph Execution: Run the investment analysis pipeline
            4. Portfolio Calculation: Compute costs and remaining budget
            5. Response Formatting: Structure output with analysis notes
            
        Example Request:
            {
                "budget": 10000,
                "tickers": ["AAPL", "GOOGL", "MSFT"],
                "k": 3,
                "use_news": true,
                "news_days": 14,
                "good_news_threshold": 0.25,
                "news_boost": 0.25
            }
            
        Example Response:
            {
                "picks": [
                    {
                        "ticker": "AAPL",
                        "price": 150.0,
                        "qty": 10,
                        "cost": 1500.0,
                        "momentum": 0.05,
                        "vol": 0.02,
                        "score": 1.25,
                        "sentiment": 0.3
                    }
                ],
                "unallocated_budget": 8500.0,
                "notes": "Scored by momentum↑, volatility↓; news-aware boost..."
            }
            
        Error Handling:
            - Invalid input parameters are caught by Pydantic validation
            - Graph execution errors are handled gracefully
            - Service timeout is set to 90 seconds for long-running analysis
            - Returns empty picks list if no valid recommendations found
            
        Performance Notes:
            - Graph is compiled once during service initialization
            - State processing is optimized for minimal memory overhead
            - Budget calculations use efficient list comprehensions
            - Response formatting minimizes data transformation overhead
        """
        # Start metrics tracking
        start_time = self.metrics.record_request_start()
        
        try:
            # Prepare state for graph execution
            state = {
                "tickers": inp.tickers,
                "budget": float(inp.budget),
                "k": int(inp.k),
                "use_news": bool(inp.use_news),
                "news_days": int(inp.news_days),
                "good_news_threshold": float(inp.good_news_threshold),
                "news_boost": float(inp.news_boost),
            }
            
            # Execute the investment analysis pipeline
            out = self.graph.invoke(state)
            
            # Calculate total spent and remaining budget
            spent = sum(p["cost"] for p in out.get("picks", []))
            allocation_rate = (spent / inp.budget) * 100 if inp.budget > 0 else 0
            
            # Record business metrics
            self.metrics.record_business_metrics(
                budget=inp.budget,
                ticker_count=len(inp.tickers),
                use_news=inp.use_news,
                picks=out.get("picks", []),
                allocation_rate=allocation_rate
            )
            
            # Record successful request completion
            duration = self.metrics.calculate_duration(start_time)
            self.metrics.record_request_success(duration=duration)
            
            return ResearchOutput(
                picks=out.get("picks", []),
                unallocated_budget=round(max(0.0, inp.budget - spent), 2),
                notes="Scored by momentum↑, volatility↓; news-aware boost for VADER compound ≥ threshold; softmax-weighted discrete allocation. Not financial advice."
            )
            
        except Exception as e:
            # Record error metrics
            duration = self.metrics.calculate_duration(start_time)
            error_type = type(e).__name__
            self.metrics.record_request_error(error_type=error_type, duration=duration)
            
            # Re-raise the exception for proper error handling
            raise

    @bentoml.api(route="/metrics")
    def get_metrics(self):
        """
        Prometheus metrics endpoint for monitoring and alerting.
        
        This endpoint exposes all the collected metrics in Prometheus format,
        allowing monitoring systems to scrape and analyze service performance.
        
        Returns:
            Prometheus-formatted metrics string containing:
            - Request counts and status codes
            - Request duration histograms
            - Active request gauge
            - Error counts by type
            - Business metrics (budget, tickers, allocations)
            
        Note:
            This endpoint is automatically discovered by Prometheus when
            configured to scrape the service. Metrics are updated in real-time
            as requests are processed.
        """
        return self.metrics.get_metrics_response()
