"""Indian broker integrations for TradingAgents.

Provides unified interfaces for Indian stock brokers:
- Zerodha (Kite Connect API)
- Angel One (SmartAPI)
- Upstox (v2 API)
- 5paisa (OpenAPI)
"""

from tradingagents.india.brokers.base import IndianBrokerBase, OrderSide, OrderType, OrderStatus
from tradingagents.india.brokers.zerodha import ZerodhaBroker
from tradingagents.india.brokers.angel_one import AngelOneBroker
from tradingagents.india.brokers.upstox import UpstoxBroker
from tradingagents.india.brokers.fivepaisa import FivePaisaBroker

BROKER_REGISTRY = {
    "zerodha": ZerodhaBroker,
    "angel_one": AngelOneBroker,
    "upstox": UpstoxBroker,
    "fivepaisa": FivePaisaBroker,
}


def create_broker(broker_name: str, **kwargs) -> IndianBrokerBase:
    """Factory function to create a broker instance.

    Args:
        broker_name: One of "zerodha", "angel_one", "upstox", "fivepaisa"
        **kwargs: Broker-specific configuration

    Returns:
        An initialized broker instance
    """
    if broker_name not in BROKER_REGISTRY:
        raise ValueError(
            f"Unknown broker '{broker_name}'. Available: {list(BROKER_REGISTRY.keys())}"
        )
    return BROKER_REGISTRY[broker_name](**kwargs)


__all__ = [
    "IndianBrokerBase",
    "OrderSide",
    "OrderType",
    "OrderStatus",
    "ZerodhaBroker",
    "AngelOneBroker",
    "UpstoxBroker",
    "FivePaisaBroker",
    "BROKER_REGISTRY",
    "create_broker",
]
