"""媛꾨떒???쒕??덉씠???섏씠?? ?대뙌??- 理쒖냼?쒖쓽 ccxt-like ?명꽣?섏씠?ㅻ? ?쒓났?⑸땲??
?섏씠??紐⑤뱶?먯꽌 遊뉗씠 ?ㅼ젣 嫄곕옒??API瑜??몄텧?섏? ?딅룄濡?援먯껜??紐⑹쟻?낅땲??
二쇱쓽: ??援ы쁽? ?꾨줈?뺤뀡 ?섏????꾨땲硫? ?뚯뒪??媛쒕컻?⑹쑝濡?理쒖냼 湲곕뒫留?援ы쁽?⑸땲??
"""
import asyncio
import random
from typing import Any, Dict, List


class SimulatedSession:
    def __init__(self, api_key=None, secret=None, password=None):
        self.api_key = api_key
        self.secret = secret
        self.password = password
        self._orders = {}
        self._last_order_id = 0

    async def fetch_balance(self):
        # ?⑥닚??媛吏?諛몃윴??
        return {"info": {"data": [{"details": [{"ccy": "USDT", "cashBal": 10000.0, "collateralEnabled": True}] }]}, "total": {"USDT": 10000.0}}

    async def fetch_positions(self):
        return []

    async def fetch_open_orders(self):
        return list(self._orders.values())

    async def fetch_tickers(self):
        # 鍮?dict?쇰줈 諛섑솚
        return {}

    async def fetch_ohlcv(self, symbol: str, timeframe="1m", limit=1000):
        # ?붾? OHLCV: ?꾩옱 ?쒓컙 湲곗? ?쒕뜡 ?곗씠??
        import time
        now = int(time.time() * 1000)
        ohlcv = []
        for i in range(limit):
            t = now - (limit - i) * 60_000
            price = 30000 + random.uniform(-1000, 1000)
            ohlcv.append([t, price, price * 0.99, price * 1.01, price, random.uniform(1, 100)])
        return ohlcv

    async def create_order(self, symbol, type_, side, amount, price=None, params=None):
        self._last_order_id += 1
        oid = str(self._last_order_id)
        order = {
            "id": oid,
            "symbol": symbol,
            "type": type_,
            "side": side,
            "amount": amount,
            "price": price or 0,
            "status": "open",
            "timestamp": int(asyncio.get_event_loop().time() * 1000),
            "info": {},
        }
        self._orders[oid] = order
        return order

    async def cancel_order(self, order_id, symbol=None):
        if order_id in self._orders:
            self._orders[order_id]["status"] = "canceled"
            return self._orders[order_id]
        raise Exception("order not found")

    async def fetch_my_trades(self, since=None, params=None):
        return []

    # sync compatible helper
    def __getattr__(self, name: str):
        async def _missing(*args, **kwargs):
            raise NotImplementedError(f"SimulatedSession.{name} not implemented")

        return _missing

