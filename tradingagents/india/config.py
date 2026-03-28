"""India-specific configuration for TradingAgents.

Provides market presets, ticker lists, exchange conventions, and
default configuration tailored for Indian equity markets (NSE/BSE).
"""

import os

# Popular Nifty 50 constituent tickers (NSE format for yfinance: SYMBOL.NS)
NIFTY50_TICKERS = [
    "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "ICICIBANK.NS",
    "HINDUNILVR.NS", "SBIN.NS", "BHARTIARTL.NS", "ITC.NS", "KOTAKBANK.NS",
    "LT.NS", "AXISBANK.NS", "ASIANPAINT.NS", "MARUTI.NS", "HCLTECH.NS",
    "SUNPHARMA.NS", "BAJFINANCE.NS", "TITAN.NS", "WIPRO.NS", "ULTRACEMCO.NS",
    "ONGC.NS", "NTPC.NS", "POWERGRID.NS", "TATAMOTORS.NS", "TATASTEEL.NS",
    "M&M.NS", "ADANIENT.NS", "ADANIPORTS.NS", "BAJAJFINSV.NS", "TECHM.NS",
    "NESTLEIND.NS", "JSWSTEEL.NS", "INDUSINDBK.NS", "COALINDIA.NS", "HDFCLIFE.NS",
    "SBILIFE.NS", "DIVISLAB.NS", "GRASIM.NS", "BPCL.NS", "BRITANNIA.NS",
    "CIPLA.NS", "DRREDDY.NS", "EICHERMOT.NS", "HEROMOTOCO.NS", "APOLLOHOSP.NS",
    "TATACONSUM.NS", "LTIM.NS", "BAJAJ-AUTO.NS", "HINDALCO.NS", "SHRIRAMFIN.NS",
]

# Sensex 30 constituent tickers (BSE format for yfinance: SYMBOL.BO)
SENSEX30_TICKERS = [
    "RELIANCE.BO", "TCS.BO", "HDFCBANK.BO", "INFY.BO", "ICICIBANK.BO",
    "HINDUNILVR.BO", "SBIN.BO", "BHARTIARTL.BO", "ITC.BO", "KOTAKBANK.BO",
    "LT.BO", "AXISBANK.BO", "ASIANPAINT.BO", "MARUTI.BO", "HCLTECH.BO",
    "SUNPHARMA.BO", "BAJFINANCE.BO", "TITAN.BO", "WIPRO.BO", "ULTRACEMCO.BO",
    "NTPC.BO", "POWERGRID.BO", "TATAMOTORS.BO", "M&M.BO", "TECHM.BO",
    "NESTLEIND.BO", "INDUSINDBK.BO", "BAJAJ-AUTO.BO", "TATASTEEL.BO", "JSWSTEEL.BO",
]

# Common Indian sector indices
INDIAN_INDICES = {
    "NIFTY_50": "^NSEI",
    "SENSEX": "^BSESN",
    "NIFTY_BANK": "^NSEBANK",
    "NIFTY_IT": "^CNXIT",
    "NIFTY_PHARMA": "^CNXPHARMA",
    "NIFTY_AUTO": "^CNXAUTO",
    "NIFTY_FMCG": "^CNXFMCG",
    "NIFTY_METAL": "^CNXMETAL",
    "NIFTY_REALTY": "^CNXREALTY",
    "NIFTY_ENERGY": "^CNXENERGY",
    "NIFTY_INFRA": "^CNXINFRA",
    "NIFTY_MIDCAP_50": "^NSEMDCP50",
    "NIFTY_SMALLCAP_50": "NIFTYSMLCP50.NS",
    "INDIA_VIX": "^INDIAVIX",
}

# Indian market exchange suffixes for yfinance
EXCHANGE_SUFFIXES = {
    "NSE": ".NS",   # National Stock Exchange
    "BSE": ".BO",   # Bombay Stock Exchange
}

# Indian market hours (IST - UTC+5:30)
MARKET_HOURS = {
    "pre_open_start": "09:00",
    "pre_open_end": "09:08",
    "market_open": "09:15",
    "market_close": "15:30",
    "post_close_start": "15:40",
    "post_close_end": "16:00",
    "timezone": "Asia/Kolkata",
    "utc_offset": "+05:30",
}

# Settlement convention
SETTLEMENT = {
    "equity": "T+1",        # India moved to T+1 settlement in 2023
    "derivatives": "T+1",
    "clearing_corp": "NSCCL/ICCL",
}

# Regulatory bodies
REGULATORS = {
    "market_regulator": "SEBI (Securities and Exchange Board of India)",
    "central_bank": "RBI (Reserve Bank of India)",
    "exchanges": ["NSE (National Stock Exchange)", "BSE (Bombay Stock Exchange)"],
    "depositories": ["NSDL (National Securities Depository Limited)", "CDSL (Central Depository Services Limited)"],
}

# Indian economic indicators to track
INDIAN_ECONOMIC_INDICATORS = [
    "RBI Repo Rate",
    "RBI Reverse Repo Rate",
    "CPI Inflation (India)",
    "WPI Inflation (India)",
    "IIP (Index of Industrial Production)",
    "GDP Growth Rate (India)",
    "INR/USD Exchange Rate",
    "FII/FPI Net Investment",
    "DII Net Investment",
    "India 10-Year Government Bond Yield",
    "Current Account Deficit",
    "Fiscal Deficit",
    "GST Collection",
    "PMI Manufacturing (India)",
    "PMI Services (India)",
]

# Indian broker API configurations
BROKER_CONFIGS = {
    "zerodha": {
        "name": "Zerodha (Kite Connect)",
        "api_base": "https://api.kite.trade",
        "websocket": "wss://ws.kite.trade",
        "env_vars": {
            "api_key": "ZERODHA_API_KEY",
            "api_secret": "ZERODHA_API_SECRET",
            "access_token": "ZERODHA_ACCESS_TOKEN",
        },
        "order_types": ["MARKET", "LIMIT", "SL", "SL-M"],
        "exchanges": ["NSE", "BSE", "NFO", "CDS", "MCX"],
    },
    "angel_one": {
        "name": "Angel One (SmartAPI)",
        "api_base": "https://apiconnect.angelone.in",
        "websocket": "wss://smartapi-ws.angelone.in/smart-stream",
        "env_vars": {
            "api_key": "ANGEL_ONE_API_KEY",
            "client_id": "ANGEL_ONE_CLIENT_ID",
            "password": "ANGEL_ONE_PASSWORD",
            "totp_secret": "ANGEL_ONE_TOTP_SECRET",
        },
        "order_types": ["MARKET", "LIMIT", "STOPLOSS_LIMIT", "STOPLOSS_MARKET"],
        "exchanges": ["NSE", "BSE", "NFO", "MCX"],
    },
    "upstox": {
        "name": "Upstox",
        "api_base": "https://api.upstox.com/v2",
        "websocket": "wss://api.upstox.com/v2/feed/market-data-feed",
        "env_vars": {
            "api_key": "UPSTOX_API_KEY",
            "api_secret": "UPSTOX_API_SECRET",
            "access_token": "UPSTOX_ACCESS_TOKEN",
        },
        "order_types": ["MARKET", "LIMIT", "SL", "SL-M"],
        "exchanges": ["NSE_EQ", "BSE_EQ", "NSE_FO", "MCX_FO"],
    },
    "fivepaisa": {
        "name": "5paisa",
        "api_base": "https://openapi.5paisa.com",
        "env_vars": {
            "app_name": "FIVEPAISA_APP_NAME",
            "app_source": "FIVEPAISA_APP_SOURCE",
            "user_id": "FIVEPAISA_USER_ID",
            "password": "FIVEPAISA_PASSWORD",
            "user_key": "FIVEPAISA_USER_KEY",
            "encryption_key": "FIVEPAISA_ENCRYPTION_KEY",
        },
        "order_types": ["BUY", "SELL"],
        "exchanges": ["N", "B", "M"],
    },
}


def get_india_config(base_config=None):
    """Generate a complete India-specific configuration for TradingAgents.

    Args:
        base_config: Optional base config dict to extend. If None, uses DEFAULT_CONFIG.

    Returns:
        Configuration dict tailored for Indian markets.
    """
    from tradingagents.default_config import DEFAULT_CONFIG

    config = (base_config or DEFAULT_CONFIG).copy()

    # Override data vendors to use India-aware providers
    config["data_vendors"] = {
        "core_stock_apis": "yfinance",
        "technical_indicators": "yfinance",
        "fundamental_data": "yfinance",
        "news_data": "india_news",
    }

    # India-specific settings
    config["market_preset"] = "india"
    config["currency"] = "INR"
    config["timezone"] = "Asia/Kolkata"
    config["exchange"] = "NSE"
    config["market_hours"] = MARKET_HOURS
    config["settlement"] = SETTLEMENT
    config["regulators"] = REGULATORS
    config["economic_indicators"] = INDIAN_ECONOMIC_INDICATORS
    config["default_exchange_suffix"] = ".NS"
    config["broker"] = None  # Set to "zerodha", "angel_one", "upstox", or "fivepaisa"

    return config


# Full INDIA_CONFIG preset for quick use
INDIA_CONFIG = get_india_config()
