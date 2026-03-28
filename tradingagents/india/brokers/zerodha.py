"""Zerodha Kite Connect broker integration.

Provides order placement, position tracking, and market data
via the Kite Connect API (https://kite.trade).

Requires:
    pip install kiteconnect

Environment variables:
    ZERODHA_API_KEY: Kite Connect API key
    ZERODHA_API_SECRET: Kite Connect API secret
    ZERODHA_ACCESS_TOKEN: Session access token (generated via login flow)
"""

import os
from typing import Dict, List, Optional, Any
from datetime import datetime

from tradingagents.india.brokers.base import (
    IndianBrokerBase,
    Order,
    OrderSide,
    OrderType,
    OrderStatus,
    ProductType,
    Position,
    Holding,
)


# Mapping from our enums to Kite Connect constants
_ORDER_TYPE_MAP = {
    OrderType.MARKET: "MARKET",
    OrderType.LIMIT: "LIMIT",
    OrderType.STOP_LOSS: "SL",
    OrderType.STOP_LOSS_MARKET: "SL-M",
}

_PRODUCT_MAP = {
    ProductType.CNC: "CNC",
    ProductType.MIS: "MIS",
    ProductType.NRML: "NRML",
}

_SIDE_MAP = {
    OrderSide.BUY: "BUY",
    OrderSide.SELL: "SELL",
}


class ZerodhaBroker(IndianBrokerBase):
    """Zerodha Kite Connect broker adapter.

    Usage:
        broker = ZerodhaBroker()
        broker.authenticate()
        order = broker.place_order("RELIANCE", "NSE", OrderSide.BUY, 10)
    """

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.api_key = kwargs.get("api_key") or os.environ.get("ZERODHA_API_KEY", "")
        self.api_secret = kwargs.get("api_secret") or os.environ.get("ZERODHA_API_SECRET", "")
        self.access_token = kwargs.get("access_token") or os.environ.get("ZERODHA_ACCESS_TOKEN", "")
        self._kite = None

    def authenticate(self) -> bool:
        """Authenticate with Kite Connect using access token."""
        try:
            from kiteconnect import KiteConnect

            self._kite = KiteConnect(api_key=self.api_key)
            if self.access_token:
                self._kite.set_access_token(self.access_token)
                # Verify by fetching profile
                self._kite.profile()
                self._authenticated = True
            else:
                print(
                    "Zerodha: No access token provided. "
                    "Generate one via the Kite login flow at "
                    f"https://kite.zerodha.com/connect/login?v=3&api_key={self.api_key}"
                )
                self._authenticated = False
        except ImportError:
            print("Zerodha: 'kiteconnect' package not installed. Run: pip install kiteconnect")
            self._authenticated = False
        except Exception as e:
            print(f"Zerodha authentication failed: {e}")
            self._authenticated = False
        return self._authenticated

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
        if not self._kite:
            raise RuntimeError("Not authenticated. Call authenticate() first.")

        params = {
            "tradingsymbol": symbol,
            "exchange": exchange,
            "transaction_type": _SIDE_MAP[side],
            "quantity": quantity,
            "order_type": _ORDER_TYPE_MAP[order_type],
            "product": _PRODUCT_MAP[product],
        }
        if price > 0:
            params["price"] = price
        if trigger_price > 0:
            params["trigger_price"] = trigger_price

        order_id = self._kite.place_order(variety="regular", **params)

        return Order(
            order_id=str(order_id),
            symbol=symbol,
            exchange=exchange,
            side=side,
            order_type=order_type,
            product=product,
            quantity=quantity,
            price=price,
            trigger_price=trigger_price,
            status=OrderStatus.PENDING,
            timestamp=datetime.now(),
        )

    def get_order_status(self, order_id: str) -> Order:
        if not self._kite:
            raise RuntimeError("Not authenticated.")

        history = self._kite.order_history(order_id)
        latest = history[-1] if history else {}

        status_map = {
            "COMPLETE": OrderStatus.COMPLETE,
            "CANCELLED": OrderStatus.CANCELLED,
            "REJECTED": OrderStatus.REJECTED,
            "OPEN": OrderStatus.OPEN,
        }

        return Order(
            order_id=order_id,
            symbol=latest.get("tradingsymbol", ""),
            exchange=latest.get("exchange", ""),
            side=OrderSide(latest.get("transaction_type", "BUY")),
            quantity=latest.get("quantity", 0),
            filled_quantity=latest.get("filled_quantity", 0),
            average_price=latest.get("average_price", 0.0),
            status=status_map.get(latest.get("status", ""), OrderStatus.PENDING),
            raw_response=latest,
        )

    def cancel_order(self, order_id: str) -> bool:
        if not self._kite:
            raise RuntimeError("Not authenticated.")
        try:
            self._kite.cancel_order(variety="regular", order_id=order_id)
            return True
        except Exception:
            return False

    def get_positions(self) -> List[Position]:
        if not self._kite:
            raise RuntimeError("Not authenticated.")

        positions = self._kite.positions()
        result = []
        for pos in positions.get("net", []):
            result.append(
                Position(
                    symbol=pos.get("tradingsymbol", ""),
                    exchange=pos.get("exchange", ""),
                    quantity=pos.get("quantity", 0),
                    average_price=pos.get("average_price", 0.0),
                    last_price=pos.get("last_price", 0.0),
                    pnl=pos.get("pnl", 0.0),
                    raw_response=pos,
                )
            )
        return result

    def get_holdings(self) -> List[Holding]:
        if not self._kite:
            raise RuntimeError("Not authenticated.")

        holdings = self._kite.holdings()
        result = []
        for h in holdings:
            result.append(
                Holding(
                    symbol=h.get("tradingsymbol", ""),
                    exchange=h.get("exchange", ""),
                    quantity=h.get("quantity", 0),
                    average_price=h.get("average_price", 0.0),
                    last_price=h.get("last_price", 0.0),
                    pnl=h.get("pnl", 0.0),
                    day_change=h.get("day_change", 0.0),
                    day_change_pct=h.get("day_change_percentage", 0.0),
                    raw_response=h,
                )
            )
        return result

    def get_margins(self) -> Dict[str, Any]:
        if not self._kite:
            raise RuntimeError("Not authenticated.")
        return self._kite.margins()

    def get_ltp(self, symbol: str, exchange: str = "NSE") -> Optional[float]:
        if not self._kite:
            return None
        try:
            key = f"{exchange}:{symbol}"
            data = self._kite.ltp(key)
            return data.get(key, {}).get("last_price")
        except Exception:
            return None
