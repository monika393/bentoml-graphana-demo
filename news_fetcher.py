# news_fetcher.py
"""
News fetching and sentiment analysis module for stock market analysis.

This module provides functionality to fetch recent news headlines for stock tickers
and analyze their sentiment using VADER sentiment analysis. It integrates with
yfinance for news retrieval and provides sentiment scores for investment decisions.
"""

from typing import Dict, List, Any
import time
import numpy as np
import yfinance as yf
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer


class NewsFetcher:
    """
    Node for fetching news headlines and calculating sentiment scores.
    
    This class handles the retrieval of recent news headlines for stock tickers
    and performs sentiment analysis to provide sentiment scores. The sentiment
    analysis uses VADER (Valence Aware Dictionary and sEntiment Reasoner) which
    is particularly effective for financial and social media text.
    
    Attributes:
        _analyzer (SentimentIntensityAnalyzer): VADER sentiment analyzer instance
        
    Methods:
        _fetch_news_headlines: Internal method to fetch news headlines for a ticker
        _headline_sentiment: Internal method to calculate sentiment for headlines
        fetch_news: Main node function that processes state and returns updated state
    """
    
    def __init__(self):
        """
        Initialize the NewsFetcher with a VADER sentiment analyzer.
        
        The sentiment analyzer is lightweight and doesn't require downloading
        additional models, making it suitable for production use.
        """
        # Initialize sentiment analyzer (lightweight, no download)
        self._analyzer = SentimentIntensityAnalyzer()
    
    def _fetch_news_headlines(self, ticker: str, days: int = 14, max_items: int = 8):
        """
        Fetch news headlines for a given ticker within specified time range.
        
        Retrieves news articles from yfinance and filters them based on:
        - Publication time (within specified number of days)
        - Availability of title content
        - Maximum number of items to return
        
        Args:
            ticker: Stock ticker symbol (e.g., 'AAPL')
            days: Number of days to look back for news (default: 14)
            max_items: Maximum number of headlines to return (default: 8)
            
        Returns:
            List of news headline dictionaries, each containing:
            - title: News headline text
            - time: Unix timestamp of publication
            - link: URL to the full article (if available)
            - publisher: News source/publisher (if available)
            
        Note:
            - Headlines are sorted by publication time (newest first)
            - Returns empty list if no news available or on error
            - Handles missing or malformed news data gracefully
        """
        try:
            tk = yf.Ticker(ticker)
            items = tk.news or []  
            if not items:
                return []
            now = int(time.time())
            horizon = now - days * 86400
            kept = []
            for it in items:
                ts = int(it.get("providerPublishTime", 0)) or 0
                if ts >= horizon and "title" in it and it["title"]:
                    kept.append({"title": it["title"], "time": ts, "link": it.get("link"), "publisher": it.get("publisher")})
            kept.sort(key=lambda x: x["time"], reverse=True)
            return kept[:max_items]
        except Exception:
            return []
    
    def _headline_sentiment(self, headlines: List[Dict[str, Any]]):
        """
        Calculate compound sentiment score averaged across headlines.
        
        Uses VADER sentiment analysis to score each headline and returns
        the average compound sentiment score. The compound score ranges from
        -1 (very negative) to +1 (very positive).
        
        Args:
            headlines: List of headline dictionaries, each with a 'title' field
            
        Returns:
            Float representing the average compound sentiment score:
            - Range: [-1.0, 1.0]
            - Negative values indicate bearish sentiment
            - Positive values indicate bullish sentiment
            - 0.0 indicates neutral sentiment or no headlines
            
        Note:
            - VADER is particularly good at handling financial and social media text
            - Compound score combines positive, negative, and neutral scores
            - Returns 0.0 if no headlines provided
        """
        if not headlines:
            return 0.0
        scores = []
        for h in headlines:
            s = self._analyzer.polarity_scores(h["title"]).get("compound", 0.0)
            scores.append(s)
        return float(np.mean(scores)) if scores else 0.0
    
    def fetch_news(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main node function to fetch news and update state.
        
        This is the main entry point for the news fetching node in the LangGraph.
        It processes the input state, fetches news for all tickers, calculates
        sentiment scores, and returns an updated state with the news data.
        
        Args:
            state: Current graph state containing:
                - tickers: List of stock ticker symbols
                - use_news: Boolean flag to enable/disable news processing (default: True)
                - news_days: Number of days to look back for news (default: 14)
                
        Returns:
            Updated state dictionary with new 'news' field containing sentiment
            analysis and headlines for all tickers. The returned state maintains
            all original fields and adds:
            - news: Dictionary mapping tickers to their news data:
                {
                    'AAPL': {
                        'sentiment': 0.25,
                        'headlines': [{'title': '...', 'time': 1234567890, ...}]
                    }
                }
                
        Note:
            - If use_news is False, returns empty news dictionary
            - Each ticker gets sentiment score and list of recent headlines
            - Sentiment scores are averaged across all headlines for each ticker
        """
        if not state.get("use_news", True):
            return {**state, "news": {}}

        days = int(state.get("news_days", 14))
        news: Dict[str, Any] = {}
        for t in state["tickers"]:
            hds = self._fetch_news_headlines(t, days=days, max_items=8)
            sent = self._headline_sentiment(hds)
            news[t] = {"sentiment": sent, "headlines": hds}
        return {**state, "news": news} 