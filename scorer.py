# scorer.py
"""
Stock scoring and portfolio allocation module for investment analysis.

This module provides functionality to score stock tickers based on multiple factors
including momentum, volatility, and news sentiment, then allocate a budget across
the top-scoring stocks using sophisticated portfolio optimization techniques.
"""

from typing import Dict, List, Any
import numpy as np


class Scorer:
    """
    Node for scoring tickers and allocating budget to picks.
    
    This class implements a comprehensive scoring system that combines technical
    indicators (momentum, volatility) with sentiment analysis to rank stocks.
    It then uses softmax-based allocation and greedy optimization to distribute
    a budget across the top-scoring stocks while respecting budget constraints.
    
    The scoring algorithm:
    1. Calculates z-scores for momentum and volatility metrics
    2. Combines them with weights (60% momentum, 40% volatility)
    3. Applies news sentiment boost for positive sentiment stocks
    4. Uses softmax probabilities for initial budget allocation
    5. Optimizes allocation with greedy top-up strategies
    
    Attributes:
        None (all methods are static)
        
    Methods:
        _z: Calculate z-scores for normalization
        _softmax: Calculate softmax probabilities with temperature parameter
        score_and_pick: Main node function for scoring and portfolio allocation
    """
    
    @staticmethod
    def _z(x: np.ndarray) -> np.ndarray:
        """
        Calculate z-scores for an array of values.
        
        Z-scores normalize the data by subtracting the mean and dividing by
        the standard deviation, making different metrics comparable.
        
        Args:
            x: Input numpy array of numerical values
            
        Returns:
            Numpy array of z-scores where:
            - 0.0 represents the mean value
            - Positive values are above the mean
            - Negative values are below the mean
            - Values typically range from -3 to +3
            
        Note:
            - Adds small epsilon (1e-12) to prevent division by zero
            - Handles NaN values gracefully through numpy operations
        """
        m, s = np.nanmean(x), np.nanstd(x)
        return (x - m) / (s + 1e-12)
    
    @staticmethod
    def _softmax(x: np.ndarray, beta: float = 1.0) -> np.ndarray:
        """
        Calculate softmax probabilities with temperature parameter beta.
        
        Softmax converts raw scores into probability distributions. The beta
        parameter controls the "sharpness" of the distribution:
        - Higher beta (e.g., 2.0) creates more concentrated probabilities
        - Lower beta (e.g., 0.5) creates more uniform probabilities
        
        Args:
            x: Input numpy array of raw scores
            beta: Temperature parameter controlling distribution sharpness (default: 1.0)
            
        Returns:
            Numpy array of probabilities that sum to 1.0, where:
            - Higher input scores get higher probabilities
            - All values are positive and sum to 1.0
            - Beta > 1 makes the distribution more peaked
            - Beta < 1 makes the distribution more uniform
            
        Note:
            - Subtracts max value before exponentiation for numerical stability
            - Adds small epsilon (1e-12) to prevent division by zero
        """
        x = x - np.max(x)
        e = np.exp(beta * x)
        return e / (e.sum() + 1e-12)
    
    def score_and_pick(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main node function to score tickers and allocate budget to picks.
        
        This is the core algorithm that:
        1. Filters tickers based on data quality and price validity
        2. Calculates base scores from momentum and volatility metrics
        3. Applies news sentiment boosts for positive sentiment stocks
        4. Selects top candidates and allocates budget using softmax weights
        5. Optimizes allocation with greedy strategies and budget constraints
        6. Returns final portfolio picks with detailed metrics
        
        Args:
            state: Current graph state containing:
                - tickers: List of stock ticker symbols
                - budget: Available investment budget (float)
                - k: Number of stocks to pick (int, default: 3)
                - data: Dictionary of price/momentum/volatility data from DataFetcher
                - news: Dictionary of sentiment data from NewsFetcher
                - use_news: Boolean to enable news sentiment boost (default: True)
                - good_news_threshold: Sentiment threshold for boost (default: 0.25)
                - news_boost: Multiplicative boost factor (default: 0.25)
                
        Returns:
            Updated state dictionary with new 'scores' and 'picks' fields:
            - scores: Dictionary mapping tickers to their final scores
            - picks: List of selected stocks with detailed information:
                [
                    {
                        'ticker': 'AAPL',
                        'price': 150.0,
                        'qty': 10,
                        'cost': 1500.0,
                        'momentum': 0.05,
                        'vol': 0.02,
                        'score': 1.25,
                        'sentiment': 0.3
                    }
                ]
                
        Algorithm Details:
            1. Base Scoring:
               - Momentum weight: 60%, Volatility weight: 40%
               - Higher momentum and lower volatility = better score
               
            2. News Boost:
               - Stocks with sentiment >= threshold get score boost
               - Boost = base_score * (1 + news_boost)
               
            3. Portfolio Allocation:
               - Select top M candidates (M = max(k, k+5))
               - Use softmax with beta=2.0 for sharp probability distribution
               - Allocate budget proportionally to probabilities
               - Ensure minimum 1 share for top-k stocks if budget allows
               
            4. Optimization:
               - Greedy top-up strategy for remaining budget
               - Prioritize good-news stocks during optimization
               - Final selection by (quantity * score) then by score
               
        Note:
            - Handles edge cases like insufficient budget, missing data
            - Falls back to greedy one-share allocation if softmax fails
            - Returns empty picks if no valid tickers found
            - All monetary values rounded to 2 decimal places
        """
        k = max(1, int(state.get("k", 3)))
        budget = float(state["budget"])
        data = state["data"]
        news = state.get("news", {})

        # base universe: finite, positive prices
        tickers = [t for t in state["tickers"] if np.isfinite(data.get(t, {}).get("price", np.nan)) and data[t]["price"] > 0]
        if not tickers:
            return {**state, "scores": {}, "picks": []}

        mom = np.array([data[t]["momentum"] for t in tickers], dtype=float)
        vol = np.array([data[t]["vol"] for t in tickers], dtype=float)
        if np.isnan(vol).any():
            med = np.nanmedian(vol)
            vol[np.isnan(vol)] = 0.0 if np.isnan(med) else med

        mom_z = self._z(mom)
        vol_z = self._z(vol)

        base_scores = 0.6 * mom_z - 0.4 * vol_z  # higher is better

        # --- news-aware boost ---
        use_news = state.get("use_news", True)
        good_news_threshold = float(state.get("good_news_threshold", 0.25))  # ~VADER's positive territory
        news_boost = float(state.get("news_boost", 0.25))                    # +25% score if "good"
        sentiments = np.array([news.get(t, {}).get("sentiment", 0.0) for t in tickers], dtype=float) if use_news else np.zeros(len(tickers))
        good_mask = sentiments >= good_news_threshold
        boosted_scores = base_scores.copy()
        boosted_scores[good_mask] *= (1.0 + news_boost)

        # --- choose M candidates then allocate with softmax weights ---
        M = max(k, min(len(tickers), k + 5))
        order = np.argsort(-boosted_scores)
        cand_idx = order[:M]
        cand_tickers = [tickers[i] for i in cand_idx]
        cand_scores = boosted_scores[cand_idx]
        cand_prices = np.array([data[t]["price"] for t in cand_tickers], dtype=float)

        # softmax weights → initial fractional budget per name (sharper beta for clearer separation)
        weights = self._softmax(cand_scores, beta=2.0)
        per_cost = weights * budget

        # discrete shares
        qty = np.floor(per_cost / cand_prices).astype(int)

        # ensure at least 1 share for the top-k if possible
        for i in range(min(k, len(cand_tickers))):
            if qty[i] == 0 and cand_prices[i] <= budget:
                qty[i] = 1

        # prune zero-qty
        qty_list = []
        for i, q in enumerate(qty):
            if q > 0:
                qty_list.append((cand_tickers[i], int(q), float(cand_prices[i]), float(cand_scores[i])))
        if not qty_list:
            # fallback: greedy one-share picks by (score/price)
            rank = np.argsort(-cand_scores / (cand_prices + 1e-9))
            picks = []
            remaining = budget
            for i in rank:
                t = cand_tickers[i]
                p = float(cand_prices[i])
                if p <= remaining:
                    picks.append({"ticker": t, "price": p, "qty": 1, "cost": round(p, 2),
                                  "momentum": float(data[t]["momentum"]),
                                  "vol": float(data[t]["vol"]),
                                  "score": float([s for tt, q2, pr, s in qty_list if tt == t] or [cand_scores[i]])})
                    remaining -= p
                    if len(picks) >= k:
                        break
            return {**state, "scores": {t: float(s) for t, s in zip(cand_tickers, cand_scores)},
                    "picks": picks}

        # compute spend and leftover
        spend = sum(q * pr for (_, q, pr, _) in qty_list)
        remaining = budget - spend

        # --- extra optimization when "good news": try to top-up those first ---
        if use_news:
            # order by (good-news first, then score/price ratio)
            boost_score = []
            for t, q, pr, s in qty_list:
                sent = news.get(t, {}).get("sentiment", 0.0)
                is_good = sent >= good_news_threshold
                boost_score.append((int(is_good), s / (pr + 1e-9), t))
            boost_order = sorted(boost_score, key=lambda x: (-x[0], -x[1]))
            # greedy top-up one share at a time
            changed = True
            safety = 0
            while remaining > 0 and changed and safety < 1000:
                changed = False
                for _, _, t in boost_order:
                    pr = float(data[t]["price"])
                    if pr <= remaining + 1e-9:
                        # find and increase qty
                        for j, (tt, q, p, s) in enumerate(qty_list):
                            if tt == t:
                                qty_list[j] = (tt, q + 1, p, s)
                                remaining -= pr
                                changed = True
                                break
                safety += 1

        # finalize: pick top-k by (qty * score), ties by score
        qty_list.sort(key=lambda x: (x[1] * x[3], x[3]), reverse=True)
        selected = qty_list[:k]

        picks = []
        for t, q, pr, s in selected:
            picks.append({
                "ticker": t,
                "price": pr,
                "qty": int(q),
                "cost": round(pr * q, 2),
                "momentum": float(data[t]["momentum"]),
                "vol": float(data[t]["vol"]),
                "score": float(s),
                "sentiment": float(news.get(t, {}).get("sentiment", 0.0)) if use_news else 0.0
            })

        return {**state,
                "scores": {t: float(s) for t, s in zip(cand_tickers, cand_scores)},
                "picks": picks} 