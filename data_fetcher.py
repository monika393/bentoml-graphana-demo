# data_fetcher.py
"""
Data fetching module for stock market analysis.

This module provides functionality to fetch historical price data and calculate
key financial metrics (price, momentum, volatility) for a list of stock tickers.
Uses yfinance for data retrieval and numpy for calculations.
"""

from typing import Dict, List, Any
import numpy as np
import yfinance as yf


class DataFetcher:
    """
    Node for fetching price data and calculating metrics for tickers.
    
    This class handles the retrieval of historical stock data and computes
    essential financial metrics including current price, momentum, and volatility.
    It serves as a data processing node in the LangGraph pipeline.
    
    Attributes:
        None (all methods are static)
    
    Methods:
        _fetch_metrics: Internal method to fetch and calculate metrics for tickers
        fetch_data: Main node function that processes state and returns updated state
    """
    
    @staticmethod
    def _fetch_metrics(tickers: List[str]) -> Dict[str, Dict[str, float]]:
        """
        Fetch price, momentum, and volatility metrics for given tickers.
        
        Retrieves 6-month historical data for each ticker and calculates:
        - Current price (latest closing price)
        - Momentum (3-month price change, fallback to 21-day if insufficient data)
        - Volatility (standard deviation of returns over 63 days, fallback to available data)
        
        Args:
            tickers: List of stock ticker symbols (e.g., ['AAPL', 'GOOGL'])
            
        Returns:
            Dictionary mapping ticker symbols to their metrics:
            {
                'AAPL': {'price': 150.0, 'momentum': 0.05, 'vol': 0.02},
                'GOOGL': {'price': 2800.0, 'momentum': -0.03, 'vol': 0.015}
            }
            
        Note:
            - Handles missing data gracefully by setting metrics to NaN or 0.0
            - Momentum is calculated as (current_price / historical_price - 1.0)
            - Volatility is the standard deviation of daily returns
        """
        out: Dict[str, Dict[str, float]] = {}
        for t in tickers:
            try:
                tk = yf.Ticker(t)
                hist = tk.history(period="6mo", interval="1d")
                if hist is None or hist.empty:
                    price = float(getattr(tk, "fast_info", {}).get("last_price", np.nan))
                    out[t] = {"price": price, "momentum": 0.0, "vol": np.nan}
                    continue
                closes = hist["Close"].dropna()
                price = float(closes.iloc[-1])

                # 3-mo momentum (≈63 trading days), fallback 21d
                if len(closes) >= 63:
                    momentum = float(closes.iloc[-1] / closes.iloc[-63] - 1.0)
                elif len(closes) >= 21:
                    momentum = float(closes.iloc[-1] / closes.iloc[-21] - 1.0)
                else:
                    momentum = 0.0

                rets = closes.pct_change().dropna()
                vol = float(rets[-63:].std()) if len(rets) >= 63 else float(rets.std()) if len(rets) else np.nan
                out[t] = {"price": price, "momentum": momentum, "vol": vol}
            except Exception:
                out[t] = {"price": np.nan, "momentum": 0.0, "vol": np.nan}
        return out
    
    @staticmethod
    def fetch_data(state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Node function to fetch data and update state.
        
        This is the main entry point for the data fetching node in the LangGraph.
        It processes the input state, fetches metrics for all tickers, and returns
        an updated state with the fetched data.
        
        Args:
            state: Current graph state containing:
                - tickers: List of stock ticker symbols
                - Other optional parameters (unused in this node)
                
        Returns:
            Updated state dictionary with new 'data' field containing metrics for all tickers.
            The returned state maintains all original fields and adds:
            - data: Dictionary mapping tickers to their price, momentum, and volatility metrics
            
        Example:
            Input state: {'tickers': ['AAPL', 'GOOGL'], 'budget': 10000}
            Output state: {
                'tickers': ['AAPL', 'GOOGL'], 
                'budget': 10000,
                'data': {
                    'AAPL': {'price': 150.0, 'momentum': 0.05, 'vol': 0.02},
                    'GOOGL': {'price': 2800.0, 'momentum': -0.03, 'vol': 0.015}
                }
            }
        """
        metrics = DataFetcher._fetch_metrics(state["tickers"])
        return {**state, "data": metrics} 