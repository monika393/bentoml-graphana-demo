# graph.py
"""
LangGraph-based investment portfolio optimization system.

This module defines the main graph structure for a stock investment analysis
pipeline that combines data fetching, news sentiment analysis, and portfolio
optimization. The graph processes stock tickers through three main nodes:
1. Data fetching (price, momentum, volatility metrics)
2. News sentiment analysis (headlines and sentiment scores)
3. Scoring and portfolio allocation (multi-factor scoring with budget optimization)

The system uses LangGraph to orchestrate the workflow and provides a clean
interface for building and executing the investment analysis pipeline.
"""

from __future__ import annotations
from typing import TypedDict, List, Dict, Any
from langgraph.graph import StateGraph, END

from data_fetcher import DataFetcher
from news_fetcher import NewsFetcher
from scorer import Scorer

class State(TypedDict, total=False):
    """
    Typed dictionary representing the state of the investment analysis graph.
    
    This class defines the structure of data that flows through the graph nodes.
    All fields are optional (total=False) to allow for incremental state updates
    as the graph executes.
    
    Attributes:
        tickers: List of stock ticker symbols to analyze (e.g., ['AAPL', 'GOOGL'])
        budget: Available investment budget in dollars
        k: Number of stocks to select for the final portfolio
        use_news: Boolean flag to enable/disable news sentiment analysis
        news_days: Number of days to look back for news headlines
        good_news_threshold: Sentiment score threshold for positive news boost
        news_boost: Multiplicative factor for boosting scores of positive sentiment stocks
        data: Dictionary of price/momentum/volatility metrics for each ticker
        news: Dictionary of sentiment scores and headlines for each ticker
        scores: Final calculated scores for each ticker after all processing
        picks: Final portfolio selection with quantities, costs, and metrics
    """
    tickers: List[str]
    budget: float
    k: int
    use_news: bool
    news_days: int
    good_news_threshold: float
    news_boost: float        # multiplicative boost when good-news
    data: Dict[str, Any]
    news: Dict[str, Any]
    scores: Dict[str, float]
    picks: List[Dict[str, Any]]

def build_graph():
    """
    Build and return the compiled LangGraph for investment analysis.
    
    This function constructs a directed graph with three processing nodes:
    1. fetch_data: Retrieves price data and calculates financial metrics
    2. fetch_news: Fetches news headlines and computes sentiment scores
    3. score_and_pick: Scores stocks and allocates budget to create portfolio
    
    The graph follows a linear workflow where each node depends on the output
    of the previous node, ensuring proper data flow and state management.
    
    Returns:
        Compiled LangGraph instance ready for execution. The graph can be
        invoked with an initial state containing tickers and budget parameters.
        
    Graph Structure:
        Entry Point → fetch_data → fetch_news → score_and_pick → END
        
    Node Dependencies:
        - fetch_data: Requires 'tickers' in state
        - fetch_news: Requires 'tickers' and 'use_news' flags in state
        - score_and_pick: Requires 'tickers', 'budget', 'data', and 'news' in state
        
    Example Usage:
        graph = build_graph()
        initial_state = {
            'tickers': ['AAPL', 'GOOGL', 'MSFT'],
            'budget': 10000,
            'k': 3,
            'use_news': True
        }
        result = graph.invoke(initial_state)
        
    Note:
        - The graph automatically handles state transitions between nodes
        - Each node preserves existing state and adds new fields
        - Error handling is implemented within individual node classes
        - The graph is stateless and can be reused for multiple executions
    """
    g = StateGraph(State)
    
    # Create node instances
    data_fetcher = DataFetcher()
    news_fetcher = NewsFetcher()
    scorer = Scorer()
    
    # Add nodes
    g.add_node("fetch_data", data_fetcher.fetch_data)
    g.add_node("fetch_news", news_fetcher.fetch_news)
    g.add_node("score_and_pick", scorer.score_and_pick)
    
    # Set entry point and edges
    g.set_entry_point("fetch_data")
    g.add_edge("fetch_data", "fetch_news")
    g.add_edge("fetch_news", "score_and_pick")
    g.add_edge("score_and_pick", END)
    
    return g.compile()