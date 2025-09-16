"""
Pure-Python fallback shim for passivbot_rust.
Only minimal functions required for live run are implemented.
This is NOT performance-optimized and is intended for development/debug use.
"""
from __future__ import annotations
import math
from typing import Tuple

# ----- Rounding helpers -----

def _round_to_step(x: float, step: float) -> float:
    if step == 0:
        return x
    return round(x / step) * step


def round_(x: float, step: float) -> float:
    return _round_to_step(x, step)


def round_up(x: float, step: float) -> float:
    if step == 0:
        return x
    return math.ceil(x / step) * step


def round_dn(x: float, step: float) -> float:
    if step == 0:
        return x
    return math.floor(x / step) * step


def round_dynamic(x: float, decimals: int) -> float:
    try:
        return round(float(x), int(decimals))
    except Exception:
        return x

# Optional helpers sometimes referenced
round_dynamic_up = round_dynamic
round_dynamic_dn = round_dynamic

# ----- Order type mapping -----
_ORDER_NAME_TO_ID = {
    "empty": 0,
    "close_unstuck_long": 1001,
    "close_unstuck_short": 1002,
}
_ID_TO_ORDER_NAME = {v: k for k, v in _ORDER_NAME_TO_ID.items()}


def get_order_id_type_from_string(name: str) -> int:
    return _ORDER_NAME_TO_ID.get(name, 0)


def order_type_id_to_snake(type_id: int) -> str:
    return _ID_TO_ORDER_NAME.get(type_id, "unknown")

# ----- Basic calc helpers -----

def qty_to_cost(qty: float, price: float, c_mult: float) -> float:
    try:
        return abs(qty) * float(price) * float(c_mult)
    except Exception:
        return 0.0


def cost_to_qty(cost: float, price: float, c_mult: float) -> float:
    try:
        denom = float(price) * float(c_mult)
        if denom == 0:
            return 0.0
        return float(cost) / denom
    except Exception:
        return 0.0


def calc_pnl_long(entry_price: float, close_price: float, qty: float, c_mult: float) -> float:
    try:
        return (float(close_price) - float(entry_price)) * float(qty) * float(c_mult)
    except Exception:
        return 0.0


def calc_pnl_short(entry_price: float, close_price: float, qty: float, c_mult: float) -> float:
    try:
        return (float(entry_price) - float(close_price)) * float(qty) * float(c_mult)
    except Exception:
        return 0.0


def calc_pprice_diff_int(pside_int: int, pprice: float, price: float) -> float:
    try:
        if pprice == 0:
            return 0.0
        if pside_int == 0:  # long
            return (float(price) - float(pprice)) / float(pprice)
        else:  # short
            return (float(pprice) - float(price)) / float(pprice)
    except Exception:
        return 0.0


def calc_wallet_exposure(balance: float, position_cost: float) -> float:
    try:
        if balance <= 0:
            return 0.0
        return max(0.0, float(position_cost) / float(balance))
    except Exception:
        return 0.0


def hysteresis_rounding(value: float, prev_value: float, hysteresis: float = 0.0, precision: int = 6) -> float:
    # Simple rounding without real hysteresis behaviour (development placeholder)
    try:
        return round_dynamic(value, precision)
    except Exception:
        return value

# Convenience aliases used in code
calc_diff = lambda a, b: (a - b)

# Some code references a python version of min entry qty
# This is a simplified approximation.

def calc_min_entry_qty_py(min_qty: float, min_cost: float, price: float, qty_step: float) -> float:
    try:
        target_qty = max(float(min_qty), float(min_cost) / float(price) if price else 0.0)
        return max(qty_step, round_up(target_qty, qty_step)) if qty_step else target_qty
    except Exception:
        return min_qty or 0.0

