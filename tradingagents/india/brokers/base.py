"""Base class for Indian broker integrations.

Defines the common interface that all Indian broker adapters must implement.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any
from datetime import datetime


class OrderSide(Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderType(Enum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP_LOSS = "SL"
    STOP_LOSS_MARKET = "SL-M"


class OrderStatus(Enum):
    PENDING = "PENDING"
    OPEN = "OPEN"
    COMPLETE = "COMPLETE"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"


class ProductType(Enum):
    CNC = "CNC"           # Cash and Carry (delivery)
    MIS = "MIS"           # Margin Intraday Square-off
    NRML = "NRML"         # Normal (F&O)


@dataclass
class Order:
    """Represents a trading order."""
    order_id: Optional[str] = None
    symbol: str = ""
    exchange: str = "NSE"
    side: OrderSide = OrderSide.BUY
    order_type: OrderType = OrderType.MARKET
    product: ProductType = ProductType.CNC
    quantity: int = 0
    price: float = 0.0
    trigger_price: float = 0.0
    status: OrderStatus = OrderStatus.PENDING
    filled_quantity: int = 0
    average_price: float = 0.0
    timestamp: Optional[datetime] = None
    raw_response: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Position:
    """Represents a portfolio position."""
    symbol: str = ""
    exchange: str = "NSE"
    quantity: int = 0
    average_price: float = 0.0
    last_price: float = 0.0
    pnl: float = 0.0
    product: ProductType = ProductType.CNC
    raw_response: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Holding:
    """Represents a long-term holding (delivery)."""
    symbol: str = ""
    exchange: str = "NSE"
    quantity: int = 0
    average_price: float = 0.0
    last_price: float = 0.0
    pnl: float = 0.0
    day_change: float = 0.0
    day_change_pct: float = 0.0
    raw_response: Dict[str, Any] = field(default_factory=dict)


class IndianBrokerBase(ABC):
    """Abstract base class for Indian stock broker integrations.

    All broker adapters must implement these methods to provide a
    unified interface for order placement, position management,
    and market data retrieval.
    """

    def __init__(self, **kwargs):
        self._authenticated = False

    @property
    def is_authenticated(self) -> bool:
        return self._authenticated

    @abstractmethod
    def authenticate(self) -> bool:
        """Authenticate with the broker API.

        Returns:
            True if authentication was successful
        """
        pass

    @abstractmethod
    def place_order(
        self,
        symbol: str,
        exchange: str,
        side: OrderSide,
        quantity: int,
        order_type: OrderType = OrderType.MARKET,
        product: ProductType = ProductType.CNC,
        price: float = 0.0,
        trigger_price: float = 0.0,
    ) -> Order:
        """Place a trading order.

        Args:
            symbol: Trading symbol (e.g., "RELIANCE")
            exchange: Exchange code ("NSE" or "BSE")
            side: Buy or sell
            quantity: Number of shares
            order_type: Market, limit, stop-loss, etc.
            product: CNC (delivery), MIS (intraday), NRML (F&O)
            price: Limit price (for LIMIT orders)
            trigger_price: Trigger price (for SL orders)

        Returns:
            Order object with order details
        """
        pass

    @abstractmethod
    def get_order_status(self, order_id: str) -> Order:
        """Get the status of an order.

        Args:
            order_id: The broker-assigned order ID

        Returns:
            Order object with current status
        """
        pass

    @abstractmethod
    def cancel_order(self, order_id: str) -> bool:
        """Cancel a pending order.

        Args:
            order_id: The broker-assigned order ID

        Returns:
            True if cancellation was successful
        """
        pass

    @abstractmethod
    def get_positions(self) -> List[Position]:
        """Get current open positions.

        Returns:
            List of Position objects
        """
        pass

    @abstractmethod
    def get_holdings(self) -> List[Holding]:
        """Get current holdings (delivery positions).

        Returns:
            List of Holding objects
        """
        pass

    @abstractmethod
    def get_margins(self) -> Dict[str, Any]:
        """Get available margins and funds.

        Returns:
            Dictionary with margin details (available cash, used margin, etc.)
        """
        pass

    def get_ltp(self, symbol: str, exchange: str = "NSE") -> Optional[float]:
        """Get last traded price for a symbol.

        Default implementation returns None. Brokers can override.

        Args:
            symbol: Trading symbol
            exchange: Exchange code

        Returns:
            Last traded price or None
        """
        return None
