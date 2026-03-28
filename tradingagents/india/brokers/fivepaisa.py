"""5paisa OpenAPI broker integration.

Provides order placement, position tracking, and market data
via the 5paisa OpenAPI.

Requires:
    pip install py5paisa

Environment variables:
    FIVEPAISA_APP_NAME: Application name
    FIVEPAISA_APP_SOURCE: Application source
    FIVEPAISA_USER_ID: User ID
    FIVEPAISA_PASSWORD: Trading password
    FIVEPAISA_USER_KEY: User key
    FIVEPAISA_ENCRYPTION_KEY: Encryption key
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


_EXCHANGE_MAP = {
    "NSE": "N",
    "BSE": "B",
    "MCX": "M",
}

_ORDER_TYPE_MAP = {
    OrderType.MARKET: "MARKET",
    OrderType.LIMIT: "LIMIT",
    OrderType.STOP_LOSS: "SL",
    OrderType.STOP_LOSS_MARKET: "SL-M",
}


class FivePaisaBroker(IndianBrokerBase):
    """5paisa OpenAPI broker adapter.

    Usage:
        broker = FivePaisaBroker()
        broker.authenticate()
        order = broker.place_order("RELIANCE", "NSE", OrderSide.BUY, 10)
    """

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.app_name = kwargs.get("app_name") or os.environ.get("FIVEPAISA_APP_NAME", "")
        self.app_source = kwargs.get("app_source") or os.environ.get("FIVEPAISA_APP_SOURCE", "")
        self.user_id = kwargs.get("user_id") or os.environ.get("FIVEPAISA_USER_ID", "")
        self.password = kwargs.get("password") or os.environ.get("FIVEPAISA_PASSWORD", "")
        self.user_key = kwargs.get("user_key") or os.environ.get("FIVEPAISA_USER_KEY", "")
        self.encryption_key = kwargs.get("encryption_key") or os.environ.get("FIVEPAISA_ENCRYPTION_KEY", "")
        self._client = None

    def authenticate(self) -> bool:
        try:
            from py5paisa import FivePaisaClient

            cred = {
                "APP_NAME": self.app_name,
                "APP_SOURCE": self.app_source,
                "USER_ID": self.user_id,
                "PASSWORD": self.password,
                "USER_KEY": self.user_key,
                "ENCRYPTION_KEY": self.encryption_key,
            }
            self._client = FivePaisaClient(cred=cred)
            self._client.login(self.user_id, self.password)
            self._authenticated = True
        except ImportError:
            print("5paisa: 'py5paisa' package not installed. Run: pip install py5paisa")
            self._authenticated = False
        except Exception as e:
            print(f"5paisa authentication failed: {e}")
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
        if not self._client:
            raise RuntimeError("Not authenticated. Call authenticate() first.")

        exch = _EXCHANGE_MAP.get(exchange, exchange)
        is_intraday = product == ProductType.MIS

        self._client.place_order(
            OrderType=side.value[0],  # "B" or "S"
            Exchange=exch,
            ExchangeType="C",
            ScripCode=0,  # Must be looked up from scrip master
            Qty=quantity,
            Price=price,
            IsIntraday=is_intraday,
            StopLossPrice=trigger_price,
        )

        return Order(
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
        if not self._client:
            raise RuntimeError("Not authenticated.")

        order_book = self._client.order_book()
        for order in (order_book or []):
            if str(order.get("ExchOrderID")) == order_id:
                status_map = {
                    "Fully Executed": OrderStatus.COMPLETE,
                    "Cancelled": OrderStatus.CANCELLED,
                    "Rejected": OrderStatus.REJECTED,
                    "Pending": OrderStatus.OPEN,
                }
                return Order(
                    order_id=order_id,
                    symbol=order.get("ScripName", ""),
                    quantity=order.get("Qty", 0),
                    filled_quantity=order.get("TradedQty", 0),
                    status=status_map.get(order.get("OrderStatus", ""), OrderStatus.PENDING),
                    raw_response=order,
                )
        return Order(order_id=order_id, status=OrderStatus.PENDING)

    def cancel_order(self, order_id: str) -> bool:
        if not self._client:
            raise RuntimeError("Not authenticated.")
        try:
            self._client.cancel_order(ExchOrderID=order_id)
            return True
        except Exception:
            return False

    def get_positions(self) -> List[Position]:
        if not self._client:
            raise RuntimeError("Not authenticated.")

        positions = self._client.positions() or []
        result = []
        for pos in positions:
            result.append(
                Position(
                    symbol=pos.get("ScripName", ""),
                    exchange=pos.get("Exch", ""),
                    quantity=pos.get("NetQty", 0),
                    average_price=pos.get("BuyAvgRate", 0.0),
                    last_price=pos.get("LTP", 0.0),
                    pnl=pos.get("MTOM", 0.0),
                    raw_response=pos,
                )
            )
        return result

    def get_holdings(self) -> List[Holding]:
        if not self._client:
            raise RuntimeError("Not authenticated.")

        holdings = self._client.holdings() or []
        result = []
        for h in holdings:
            result.append(
                Holding(
                    symbol=h.get("ScripName", ""),
                    quantity=h.get("Quantity", 0),
                    average_price=h.get("AvgRate", 0.0),
                    last_price=h.get("CurrentPrice", 0.0),
                    pnl=h.get("ProfitLoss", 0.0),
                    raw_response=h,
                )
            )
        return result

    def get_margins(self) -> Dict[str, Any]:
        if not self._client:
            raise RuntimeError("Not authenticated.")
        return self._client.margin() or {}
