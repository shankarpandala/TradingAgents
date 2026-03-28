"""Upstox v2 API broker integration.

Provides order placement, position tracking, and market data
via the Upstox v2 API.

Requires:
    pip install upstox-python-sdk

Environment variables:
    UPSTOX_API_KEY: Upstox API key
    UPSTOX_API_SECRET: Upstox API secret
    UPSTOX_ACCESS_TOKEN: OAuth access token
"""

import os
import requests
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
    "NSE": "NSE_EQ",
    "BSE": "BSE_EQ",
    "NFO": "NSE_FO",
    "MCX": "MCX_FO",
}

_ORDER_TYPE_MAP = {
    OrderType.MARKET: "MARKET",
    OrderType.LIMIT: "LIMIT",
    OrderType.STOP_LOSS: "SL",
    OrderType.STOP_LOSS_MARKET: "SL-M",
}

_PRODUCT_MAP = {
    ProductType.CNC: "D",     # Delivery
    ProductType.MIS: "I",     # Intraday
    ProductType.NRML: "D",
}


class UpstoxBroker(IndianBrokerBase):
    """Upstox v2 API broker adapter.

    Usage:
        broker = UpstoxBroker()
        broker.authenticate()
        order = broker.place_order("RELIANCE", "NSE", OrderSide.BUY, 10)
    """

    API_BASE = "https://api.upstox.com/v2"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.api_key = kwargs.get("api_key") or os.environ.get("UPSTOX_API_KEY", "")
        self.api_secret = kwargs.get("api_secret") or os.environ.get("UPSTOX_API_SECRET", "")
        self.access_token = kwargs.get("access_token") or os.environ.get("UPSTOX_ACCESS_TOKEN", "")
        self._session = requests.Session()

    def _headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    def authenticate(self) -> bool:
        try:
            resp = self._session.get(
                f"{self.API_BASE}/user/profile",
                headers=self._headers(),
                timeout=10,
            )
            if resp.status_code == 200:
                self._authenticated = True
            else:
                print(f"Upstox authentication failed: {resp.text}")
                self._authenticated = False
        except Exception as e:
            print(f"Upstox authentication failed: {e}")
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
        upstox_exchange = _EXCHANGE_MAP.get(exchange, exchange)
        instrument_key = f"{upstox_exchange}|{symbol}"

        payload = {
            "quantity": quantity,
            "product": _PRODUCT_MAP[product],
            "validity": "DAY",
            "price": price if price > 0 else 0,
            "tag": "tradingagents",
            "instrument_token": instrument_key,
            "order_type": _ORDER_TYPE_MAP[order_type],
            "transaction_type": side.value,
            "disclosed_quantity": 0,
            "trigger_price": trigger_price if trigger_price > 0 else 0,
            "is_amo": False,
        }

        resp = self._session.post(
            f"{self.API_BASE}/order/place",
            headers=self._headers(),
            json=payload,
            timeout=10,
        )
        data = resp.json()
        order_id = data.get("data", {}).get("order_id", "")

        return Order(
            order_id=order_id,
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
            raw_response=data,
        )

    def get_order_status(self, order_id: str) -> Order:
        resp = self._session.get(
            f"{self.API_BASE}/order/details",
            headers=self._headers(),
            params={"order_id": order_id},
            timeout=10,
        )
        data = resp.json().get("data", {})

        status_map = {
            "complete": OrderStatus.COMPLETE,
            "cancelled": OrderStatus.CANCELLED,
            "rejected": OrderStatus.REJECTED,
            "open": OrderStatus.OPEN,
        }

        return Order(
            order_id=order_id,
            symbol=data.get("trading_symbol", ""),
            exchange=data.get("exchange", ""),
            quantity=data.get("quantity", 0),
            filled_quantity=data.get("filled_quantity", 0),
            average_price=data.get("average_price", 0.0),
            status=status_map.get(data.get("status", "").lower(), OrderStatus.PENDING),
            raw_response=data,
        )

    def cancel_order(self, order_id: str) -> bool:
        try:
            resp = self._session.delete(
                f"{self.API_BASE}/order/cancel",
                headers=self._headers(),
                params={"order_id": order_id},
                timeout=10,
            )
            return resp.status_code == 200
        except Exception:
            return False

    def get_positions(self) -> List[Position]:
        resp = self._session.get(
            f"{self.API_BASE}/portfolio/short-term-positions",
            headers=self._headers(),
            timeout=10,
        )
        positions = resp.json().get("data", []) or []
        result = []
        for pos in positions:
            result.append(
                Position(
                    symbol=pos.get("trading_symbol", ""),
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
        resp = self._session.get(
            f"{self.API_BASE}/portfolio/long-term-holdings",
            headers=self._headers(),
            timeout=10,
        )
        holdings = resp.json().get("data", []) or []
        result = []
        for h in holdings:
            result.append(
                Holding(
                    symbol=h.get("trading_symbol", ""),
                    exchange=h.get("exchange", ""),
                    quantity=h.get("quantity", 0),
                    average_price=h.get("average_price", 0.0),
                    last_price=h.get("last_price", 0.0),
                    pnl=h.get("pnl", 0.0),
                    raw_response=h,
                )
            )
        return result

    def get_margins(self) -> Dict[str, Any]:
        resp = self._session.get(
            f"{self.API_BASE}/user/get-funds-and-margin",
            headers=self._headers(),
            timeout=10,
        )
        return resp.json().get("data", {})

    def get_ltp(self, symbol: str, exchange: str = "NSE") -> Optional[float]:
        try:
            upstox_exchange = _EXCHANGE_MAP.get(exchange, exchange)
            instrument_key = f"{upstox_exchange}|{symbol}"
            resp = self._session.get(
                f"{self.API_BASE}/market-quote/ltp",
                headers=self._headers(),
                params={"instrument_key": instrument_key},
                timeout=10,
            )
            data = resp.json().get("data", {})
            for key, val in data.items():
                return val.get("last_price")
        except Exception:
            pass
        return None
