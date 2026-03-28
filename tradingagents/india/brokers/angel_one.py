"""Angel One SmartAPI broker integration.

Provides order placement, position tracking, and market data
via the Angel One SmartAPI.

Requires:
    pip install smartapi-python

Environment variables:
    ANGEL_ONE_API_KEY: SmartAPI key
    ANGEL_ONE_CLIENT_ID: Client ID
    ANGEL_ONE_PASSWORD: Trading password
    ANGEL_ONE_TOTP_SECRET: TOTP secret for 2FA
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


_ORDER_TYPE_MAP = {
    OrderType.MARKET: "MARKET",
    OrderType.LIMIT: "LIMIT",
    OrderType.STOP_LOSS: "STOPLOSS_LIMIT",
    OrderType.STOP_LOSS_MARKET: "STOPLOSS_MARKET",
}

_PRODUCT_MAP = {
    ProductType.CNC: "DELIVERY",
    ProductType.MIS: "INTRADAY",
    ProductType.NRML: "CARRYFORWARD",
}

_SIDE_MAP = {
    OrderSide.BUY: "BUY",
    OrderSide.SELL: "SELL",
}


class AngelOneBroker(IndianBrokerBase):
    """Angel One SmartAPI broker adapter.

    Usage:
        broker = AngelOneBroker()
        broker.authenticate()
        order = broker.place_order("RELIANCE-EQ", "NSE", OrderSide.BUY, 10)
    """

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.api_key = kwargs.get("api_key") or os.environ.get("ANGEL_ONE_API_KEY", "")
        self.client_id = kwargs.get("client_id") or os.environ.get("ANGEL_ONE_CLIENT_ID", "")
        self.password = kwargs.get("password") or os.environ.get("ANGEL_ONE_PASSWORD", "")
        self.totp_secret = kwargs.get("totp_secret") or os.environ.get("ANGEL_ONE_TOTP_SECRET", "")
        self._smart_api = None

    def authenticate(self) -> bool:
        try:
            from SmartApi import SmartConnect
            import pyotp

            self._smart_api = SmartConnect(api_key=self.api_key)
            totp = pyotp.TOTP(self.totp_secret).now()
            data = self._smart_api.generateSession(self.client_id, self.password, totp)

            if data.get("status"):
                self._authenticated = True
            else:
                print(f"Angel One authentication failed: {data.get('message', 'Unknown error')}")
                self._authenticated = False
        except ImportError:
            print("Angel One: 'smartapi-python' package not installed. Run: pip install smartapi-python")
            self._authenticated = False
        except Exception as e:
            print(f"Angel One authentication failed: {e}")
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
        if not self._smart_api:
            raise RuntimeError("Not authenticated. Call authenticate() first.")

        params = {
            "tradingsymbol": symbol,
            "symboltoken": "",  # Must be looked up from instrument list
            "exchange": exchange,
            "transactiontype": _SIDE_MAP[side],
            "ordertype": _ORDER_TYPE_MAP[order_type],
            "producttype": _PRODUCT_MAP[product],
            "quantity": str(quantity),
            "price": str(price) if price > 0 else "0",
            "triggerprice": str(trigger_price) if trigger_price > 0 else "0",
            "duration": "DAY",
            "variety": "NORMAL",
        }

        response = self._smart_api.placeOrder(params)

        return Order(
            order_id=str(response) if response else None,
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
        if not self._smart_api:
            raise RuntimeError("Not authenticated.")

        order_book = self._smart_api.orderBook()
        if not order_book or not order_book.get("data"):
            return Order(order_id=order_id, status=OrderStatus.PENDING)

        for order in order_book["data"]:
            if str(order.get("orderid")) == order_id:
                status_map = {
                    "complete": OrderStatus.COMPLETE,
                    "cancelled": OrderStatus.CANCELLED,
                    "rejected": OrderStatus.REJECTED,
                    "open": OrderStatus.OPEN,
                }
                return Order(
                    order_id=order_id,
                    symbol=order.get("tradingsymbol", ""),
                    exchange=order.get("exchange", ""),
                    quantity=int(order.get("quantity", 0)),
                    filled_quantity=int(order.get("filledshares", 0)),
                    average_price=float(order.get("averageprice", 0)),
                    status=status_map.get(order.get("orderstatus", "").lower(), OrderStatus.PENDING),
                    raw_response=order,
                )

        return Order(order_id=order_id, status=OrderStatus.PENDING)

    def cancel_order(self, order_id: str) -> bool:
        if not self._smart_api:
            raise RuntimeError("Not authenticated.")
        try:
            self._smart_api.cancelOrder(order_id, "NORMAL")
            return True
        except Exception:
            return False

    def get_positions(self) -> List[Position]:
        if not self._smart_api:
            raise RuntimeError("Not authenticated.")

        positions_data = self._smart_api.position()
        result = []
        if positions_data and positions_data.get("data"):
            for pos in positions_data["data"]:
                result.append(
                    Position(
                        symbol=pos.get("tradingsymbol", ""),
                        exchange=pos.get("exchange", ""),
                        quantity=int(pos.get("netqty", 0)),
                        average_price=float(pos.get("averageprice", 0)),
                        last_price=float(pos.get("ltp", 0)),
                        pnl=float(pos.get("pnl", 0)),
                        raw_response=pos,
                    )
                )
        return result

    def get_holdings(self) -> List[Holding]:
        if not self._smart_api:
            raise RuntimeError("Not authenticated.")

        holdings_data = self._smart_api.holding()
        result = []
        if holdings_data and holdings_data.get("data"):
            for h in holdings_data["data"]:
                result.append(
                    Holding(
                        symbol=h.get("tradingsymbol", ""),
                        exchange=h.get("exchange", ""),
                        quantity=int(h.get("quantity", 0)),
                        average_price=float(h.get("averageprice", 0)),
                        last_price=float(h.get("ltp", 0)),
                        pnl=float(h.get("profitandloss", 0)),
                        raw_response=h,
                    )
                )
        return result

    def get_margins(self) -> Dict[str, Any]:
        if not self._smart_api:
            raise RuntimeError("Not authenticated.")
        return self._smart_api.rmsLimit() or {}

    def get_ltp(self, symbol: str, exchange: str = "NSE") -> Optional[float]:
        if not self._smart_api:
            return None
        try:
            data = self._smart_api.ltpData(exchange, symbol, "")
            if data and data.get("data"):
                return float(data["data"].get("ltp", 0))
        except Exception:
            pass
        return None
