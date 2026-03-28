"""Example: Using TradingAgents for Indian equity markets.

This script demonstrates how to use the India-specific TradingAgentsGraph
to analyze Indian stocks traded on NSE and BSE.

Usage:
    python main_india.py

Environment variables required:
    OPENAI_API_KEY (or other LLM provider key)

Ticker format:
    - NSE: SYMBOL.NS (e.g., RELIANCE.NS, TCS.NS, INFY.NS)
    - BSE: SYMBOL.BO (e.g., RELIANCE.BO, TCS.BO, INFY.BO)
    - If no suffix, .NS is automatically appended
"""

from tradingagents.india.trading_graph import IndiaTradingAgentsGraph
from tradingagents.india.config import get_india_config

from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Create India-specific config
config = get_india_config()
config["deep_think_llm"] = "gpt-5-mini"
config["quick_think_llm"] = "gpt-5-mini"
config["max_debate_rounds"] = 1

# Configure data vendors
# news_data uses "india_news" by default in India config for India-focused news
config["data_vendors"] = {
    "core_stock_apis": "yfinance",
    "technical_indicators": "yfinance",
    "fundamental_data": "yfinance",
    "news_data": "india_news",           # India-specific news (RBI, SEBI, FII/DII)
}

# Initialize India TradingAgentsGraph
ta = IndiaTradingAgentsGraph(debug=True, config=config)

# Analyze an Indian stock (NSE)
# You can pass just the symbol and .NS will be added automatically
_, decision = ta.propagate("RELIANCE.NS", "2024-05-10")
print("\n" + "=" * 80)
print("FINAL DECISION FOR RELIANCE (NSE):")
print("=" * 80)
print(decision)

# Example with other popular Indian stocks:
# _, decision = ta.propagate("TCS.NS", "2024-05-10")
# _, decision = ta.propagate("HDFCBANK.NS", "2024-05-10")
# _, decision = ta.propagate("INFY.NS", "2024-05-10")
# _, decision = ta.propagate("ICICIBANK.BO", "2024-05-10")  # BSE

# Memorize mistakes and reflect
# ta.reflect_and_remember(1000)  # parameter is the position returns in INR
