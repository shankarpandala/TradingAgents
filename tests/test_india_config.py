"""Tests for India market configuration and utilities."""

import pytest
from datetime import date

# Mark tests that need heavy deps
try:
    import yfinance
    HAS_YFINANCE = True
except ImportError:
    HAS_YFINANCE = False

try:
    import langchain_core
    HAS_LANGCHAIN = True
except ImportError:
    HAS_LANGCHAIN = False

needs_yfinance = pytest.mark.skipif(not HAS_YFINANCE, reason="yfinance not installed")
needs_langchain = pytest.mark.skipif(not HAS_LANGCHAIN, reason="langchain_core not installed")


class TestIndiaConfig:
    """Test India-specific configuration."""

    def test_india_config_has_required_keys(self):
        from tradingagents.india.config import INDIA_CONFIG

        assert INDIA_CONFIG["market_preset"] == "india"
        assert INDIA_CONFIG["currency"] == "INR"
        assert INDIA_CONFIG["timezone"] == "Asia/Kolkata"
        assert INDIA_CONFIG["exchange"] == "NSE"
        assert INDIA_CONFIG["default_exchange_suffix"] == ".NS"

    def test_india_config_data_vendors(self):
        from tradingagents.india.config import INDIA_CONFIG

        vendors = INDIA_CONFIG["data_vendors"]
        assert vendors["news_data"] == "india_news"
        assert vendors["core_stock_apis"] == "yfinance"
        assert vendors["technical_indicators"] == "yfinance"
        assert vendors["fundamental_data"] == "yfinance"

    def test_india_config_market_hours(self):
        from tradingagents.india.config import INDIA_CONFIG

        hours = INDIA_CONFIG["market_hours"]
        assert hours["market_open"] == "09:15"
        assert hours["market_close"] == "15:30"
        assert hours["timezone"] == "Asia/Kolkata"

    def test_india_config_settlement(self):
        from tradingagents.india.config import INDIA_CONFIG

        assert INDIA_CONFIG["settlement"]["equity"] == "T+1"

    def test_get_india_config_extends_base(self):
        from tradingagents.india.config import get_india_config
        from tradingagents.default_config import DEFAULT_CONFIG

        config = get_india_config()
        # Should have base config keys
        assert "llm_provider" in config
        assert "deep_think_llm" in config
        # Plus India-specific keys
        assert config["market_preset"] == "india"

    def test_get_india_config_with_custom_base(self):
        from tradingagents.india.config import get_india_config

        base = {"llm_provider": "anthropic", "deep_think_llm": "claude-sonnet-4-6"}
        config = get_india_config(base)
        assert config["llm_provider"] == "anthropic"
        assert config["market_preset"] == "india"

    def test_nifty50_tickers(self):
        from tradingagents.india.config import NIFTY50_TICKERS

        assert len(NIFTY50_TICKERS) == 50
        assert all(t.endswith(".NS") for t in NIFTY50_TICKERS)
        assert "RELIANCE.NS" in NIFTY50_TICKERS
        assert "TCS.NS" in NIFTY50_TICKERS
        assert "INFY.NS" in NIFTY50_TICKERS

    def test_sensex30_tickers(self):
        from tradingagents.india.config import SENSEX30_TICKERS

        assert len(SENSEX30_TICKERS) == 30
        assert all(t.endswith(".BO") for t in SENSEX30_TICKERS)
        assert "RELIANCE.BO" in SENSEX30_TICKERS

    def test_indian_indices(self):
        from tradingagents.india.config import INDIAN_INDICES

        assert "NIFTY_50" in INDIAN_INDICES
        assert "SENSEX" in INDIAN_INDICES
        assert "NIFTY_BANK" in INDIAN_INDICES
        assert INDIAN_INDICES["NIFTY_50"] == "^NSEI"
        assert INDIAN_INDICES["SENSEX"] == "^BSESN"

    def test_broker_configs(self):
        from tradingagents.india.config import BROKER_CONFIGS

        assert "zerodha" in BROKER_CONFIGS
        assert "angel_one" in BROKER_CONFIGS
        assert "upstox" in BROKER_CONFIGS
        assert "fivepaisa" in BROKER_CONFIGS

        zerodha = BROKER_CONFIGS["zerodha"]
        assert zerodha["name"] == "Zerodha (Kite Connect)"
        assert "api_key" in zerodha["env_vars"]
        assert "NSE" in zerodha["exchanges"]


class TestIndiaMarketCalendar:
    """Test Indian market holiday calendar."""

    def test_is_holiday_republic_day(self):
        from tradingagents.india.market_holidays import IndianMarketCalendar

        assert IndianMarketCalendar.is_holiday(date(2025, 1, 26))
        assert IndianMarketCalendar.is_holiday(date(2026, 1, 26))

    def test_is_holiday_independence_day(self):
        from tradingagents.india.market_holidays import IndianMarketCalendar

        assert IndianMarketCalendar.is_holiday(date(2025, 8, 15))

    def test_is_holiday_diwali(self):
        from tradingagents.india.market_holidays import IndianMarketCalendar

        assert IndianMarketCalendar.is_holiday(date(2025, 10, 21))

    def test_is_not_holiday(self):
        from tradingagents.india.market_holidays import IndianMarketCalendar

        # Regular working day
        assert not IndianMarketCalendar.is_holiday(date(2025, 3, 10))

    def test_is_trading_day_weekday(self):
        from tradingagents.india.market_holidays import IndianMarketCalendar

        # Monday March 10, 2025 - not a holiday
        assert IndianMarketCalendar.is_trading_day(date(2025, 3, 10))

    def test_is_not_trading_day_weekend(self):
        from tradingagents.india.market_holidays import IndianMarketCalendar

        # Saturday
        assert not IndianMarketCalendar.is_trading_day(date(2025, 3, 8))
        # Sunday
        assert not IndianMarketCalendar.is_trading_day(date(2025, 3, 9))

    def test_is_not_trading_day_holiday(self):
        from tradingagents.india.market_holidays import IndianMarketCalendar

        # Holi 2025
        assert not IndianMarketCalendar.is_trading_day(date(2025, 3, 14))

    def test_get_previous_trading_day(self):
        from tradingagents.india.market_holidays import IndianMarketCalendar

        # After a weekend (Monday -> should return Friday if Friday is not holiday)
        prev = IndianMarketCalendar.get_previous_trading_day(date(2025, 3, 10))
        assert prev == date(2025, 3, 7)  # Friday

    def test_get_next_trading_day(self):
        from tradingagents.india.market_holidays import IndianMarketCalendar

        # Before a weekend (Friday -> should return Monday)
        nxt = IndianMarketCalendar.get_next_trading_day(date(2025, 3, 7))
        assert nxt == date(2025, 3, 10)  # Monday

    def test_get_trading_days_in_range(self):
        from tradingagents.india.market_holidays import IndianMarketCalendar

        # One week range
        days = IndianMarketCalendar.get_trading_days_in_range(
            date(2025, 3, 10), date(2025, 3, 14)
        )
        # March 14 is Holi, so we should get Mon-Thu = 4 days
        assert len(days) == 4
        assert date(2025, 3, 14) not in days

    def test_get_holidays_for_year(self):
        from tradingagents.india.market_holidays import IndianMarketCalendar

        holidays = IndianMarketCalendar.get_holidays_for_year(2025)
        assert len(holidays) > 10
        assert date(2025, 1, 26) in holidays

    def test_get_holidays_unknown_year(self):
        from tradingagents.india.market_holidays import IndianMarketCalendar

        holidays = IndianMarketCalendar.get_holidays_for_year(2099)
        assert holidays == []


class TestIndiaPrompts:
    """Test India-specific prompt context."""

    def test_india_market_context_has_key_info(self):
        from tradingagents.india.prompts import INDIA_MARKET_CONTEXT

        assert "SEBI" in INDIA_MARKET_CONTEXT
        assert "RBI" in INDIA_MARKET_CONTEXT
        assert "NSE" in INDIA_MARKET_CONTEXT
        assert "BSE" in INDIA_MARKET_CONTEXT
        assert "FII" in INDIA_MARKET_CONTEXT
        assert "DII" in INDIA_MARKET_CONTEXT
        assert "INR" in INDIA_MARKET_CONTEXT
        assert "T+1" in INDIA_MARKET_CONTEXT
        assert "9:15" in INDIA_MARKET_CONTEXT
        assert "3:30 PM" in INDIA_MARKET_CONTEXT

    def test_india_instrument_context_nse(self):
        from tradingagents.india.prompts import get_india_instrument_context

        ctx = get_india_instrument_context("RELIANCE.NS")
        assert "RELIANCE.NS" in ctx
        assert "NSE" in ctx
        assert "INR" in ctx
        assert ".NS" in ctx

    def test_india_instrument_context_bse(self):
        from tradingagents.india.prompts import get_india_instrument_context

        ctx = get_india_instrument_context("TCS.BO")
        assert "TCS.BO" in ctx
        assert "BSE" in ctx

    def test_india_risk_context(self):
        from tradingagents.india.prompts import INDIA_RISK_CONTEXT

        assert "Currency risk" in INDIA_RISK_CONTEXT
        assert "Monsoon" in INDIA_RISK_CONTEXT
        assert "Crude oil" in INDIA_RISK_CONTEXT
        assert "SEBI" in INDIA_RISK_CONTEXT


class TestIndiaBrokerBase:
    """Test India broker base classes."""

    def test_order_side_enum(self):
        from tradingagents.india.brokers.base import OrderSide

        assert OrderSide.BUY.value == "BUY"
        assert OrderSide.SELL.value == "SELL"

    def test_order_type_enum(self):
        from tradingagents.india.brokers.base import OrderType

        assert OrderType.MARKET.value == "MARKET"
        assert OrderType.LIMIT.value == "LIMIT"
        assert OrderType.STOP_LOSS.value == "SL"

    def test_order_dataclass(self):
        from tradingagents.india.brokers.base import Order, OrderSide, OrderType

        order = Order(
            symbol="RELIANCE",
            exchange="NSE",
            side=OrderSide.BUY,
            quantity=10,
        )
        assert order.symbol == "RELIANCE"
        assert order.exchange == "NSE"
        assert order.side == OrderSide.BUY
        assert order.quantity == 10

    def test_position_dataclass(self):
        from tradingagents.india.brokers.base import Position

        pos = Position(symbol="TCS", exchange="NSE", quantity=5, average_price=3500.0)
        assert pos.symbol == "TCS"
        assert pos.quantity == 5

    def test_holding_dataclass(self):
        from tradingagents.india.brokers.base import Holding

        h = Holding(symbol="INFY", quantity=100, average_price=1400.0, last_price=1500.0)
        assert h.symbol == "INFY"
        assert h.last_price == 1500.0

    def test_broker_registry(self):
        from tradingagents.india.brokers import BROKER_REGISTRY

        assert "zerodha" in BROKER_REGISTRY
        assert "angel_one" in BROKER_REGISTRY
        assert "upstox" in BROKER_REGISTRY
        assert "fivepaisa" in BROKER_REGISTRY

    def test_create_broker_factory(self):
        from tradingagents.india.brokers import create_broker

        broker = create_broker("zerodha")
        assert not broker.is_authenticated

    def test_create_broker_invalid(self):
        from tradingagents.india.brokers import create_broker

        with pytest.raises(ValueError, match="Unknown broker"):
            create_broker("nonexistent_broker")


class TestIndiaDataflowInterface:
    """Test India news vendor is wired into the interface."""

    @needs_yfinance
    def test_india_news_in_vendor_list(self):
        from tradingagents.dataflows.interface import VENDOR_LIST

        assert "india_news" in VENDOR_LIST

    @needs_yfinance
    def test_india_news_in_get_news_methods(self):
        from tradingagents.dataflows.interface import VENDOR_METHODS

        assert "india_news" in VENDOR_METHODS["get_news"]
        assert "india_news" in VENDOR_METHODS["get_global_news"]
        assert "india_news" in VENDOR_METHODS["get_insider_transactions"]

    @needs_yfinance
    def test_route_to_vendor_with_india_news(self):
        """Verify India news vendor can be resolved."""
        from tradingagents.dataflows.interface import get_category_for_method

        category = get_category_for_method("get_news")
        assert category == "news_data"

        category = get_category_for_method("get_global_news")
        assert category == "news_data"


class TestIndiaTickerHandling:
    """Test Indian ticker format handling."""

    def test_nse_ticker_format(self):
        """NSE tickers should end with .NS"""
        from tradingagents.india.config import NIFTY50_TICKERS

        for ticker in NIFTY50_TICKERS:
            assert ticker.endswith(".NS"), f"{ticker} should end with .NS"

    def test_bse_ticker_format(self):
        """BSE tickers should end with .BO"""
        from tradingagents.india.config import SENSEX30_TICKERS

        for ticker in SENSEX30_TICKERS:
            assert ticker.endswith(".BO"), f"{ticker} should end with .BO"

    def test_exchange_suffixes(self):
        from tradingagents.india.config import EXCHANGE_SUFFIXES

        assert EXCHANGE_SUFFIXES["NSE"] == ".NS"
        assert EXCHANGE_SUFFIXES["BSE"] == ".BO"

    def test_india_instrument_context_preserves_suffix(self):
        from tradingagents.india.prompts import get_india_instrument_context

        ctx = get_india_instrument_context("HDFCBANK.NS")
        assert "HDFCBANK.NS" in ctx
        assert ".NS" in ctx

    @needs_langchain
    def test_is_india_ticker(self):
        from tradingagents.india.analysts import _is_india_ticker

        assert _is_india_ticker("RELIANCE.NS")
        assert _is_india_ticker("TCS.BO")
        assert not _is_india_ticker("AAPL")
        assert not _is_india_ticker("SPY")
        assert not _is_india_ticker("CNC.TO")
