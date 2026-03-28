"""India ecosystem adaptation for TradingAgents.

This module provides India-specific market data providers, news sources,
broker integrations, and market configuration for trading on NSE and BSE.
"""

from tradingagents.india.config import INDIA_CONFIG, get_india_config, NIFTY50_TICKERS, SENSEX30_TICKERS
from tradingagents.india.market_holidays import IndianMarketCalendar

__all__ = [
    "INDIA_CONFIG",
    "get_india_config",
    "NIFTY50_TICKERS",
    "SENSEX30_TICKERS",
    "IndianMarketCalendar",
]
