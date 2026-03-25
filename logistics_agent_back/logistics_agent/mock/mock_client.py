"""Mock API client that simulates T6 logistics API responses.

Each method mirrors one T6 API endpoint and returns deterministic
data from :mod:`logistics_agent.mock.mock_data`.
"""

from __future__ import annotations

import copy
import datetime
from typing import Any, Dict, List, Optional

from logistics_agent.mock import mock_data


def _ok(data: Any = None, msg: str = "success") -> dict:
    """Build a successful T6-style response envelope."""
    return {"code": "0", "msg": msg, "data": data}


def _err(msg: str, code: str = "-1") -> dict:
    """Build a failed T6-style response envelope."""
    return {"code": code, "msg": msg, "data": None}


# ── Reverse index for fast order lookup ──────────────────────────────────

_order_index: Dict[str, dict] = {}


def _build_order_index() -> None:
    """Build a reverse index mapping all identifiers to order dicts."""
    _order_index.clear()
    for cust_num, order in mock_data.ORDERS.items():
        _order_index[cust_num] = order
        _order_index[order["systemnumber"]] = order
        _order_index[order["waybillnumber"]] = order


# Build on module load
_build_order_index()


def _find_order(order_number: str) -> Optional[dict]:
    """Look up an order by customer number, system number, or waybill number."""
    return _order_index.get(order_number)


# ====================================================================
# Order endpoints
# ====================================================================

def create_order(payload: dict) -> dict:
    """Simulate POST /api/Open/Order."""
    oid = mock_data.next_order_id()
    sys_num = f"SYS{datetime.date.today():%Y%m%d}{oid}"
    cust_num = payload.get("datas", [{}])[0].get("order", {}).get("customernumber1", f"CUST-{oid}")
    return _ok({
        "code": "0",
        "msg": "下单成功 / Order created successfully",
        "customernumber": cust_num,
        "systemnumber": sys_num,
        "waybillnumber": f"WB{oid}",
        "shortnumber": f"S{oid}",
        "isRemote": "0",
        "childs": [{"systemnumber": f"{sys_num}-1", "customernumber": f"{cust_num}-1"}],
    })


def create_fba_order(payload: dict) -> dict:
    """Simulate POST /api/Open/FBAOrder."""
    return create_order(payload)  # same structure, different endpoint


def delete_waybill(order_number: str) -> dict:
    """Simulate POST /api/Open/Delete."""
    order = _find_order(order_number)
    if not order:
        return _err(f"订单 {order_number} 不存在 / Order {order_number} not found")
    return _ok(msg=f"运单 {order_number} 已删除 / Waybill {order_number} deleted")


def get_waybill_number(order_number: str) -> dict:
    """Simulate POST /api/Open/Waybillnumber."""
    order = _find_order(order_number)
    if not order:
        return _err(f"订单 {order_number} 不存在 / Order not found")
    return _ok({
        "waybillnumber": order["waybillnumber"],
        "shortnumber": order.get("shortnumber", ""),
    })


def query_orders(page: int = 1, page_size: int = 20, **filters: Any) -> dict:
    """Simulate POST /api/Open/pageOrders."""
    all_orders = list(mock_data.ORDERS.values())
    # Apply simple filters
    if "status" in filters and filters["status"]:
        all_orders = [o for o in all_orders if o["status"] == filters["status"]]
    if "countrycode" in filters and filters["countrycode"]:
        all_orders = [o for o in all_orders if o["countrycode"] == filters["countrycode"]]
    total = len(all_orders)
    start = (page - 1) * page_size
    page_items = all_orders[start : start + page_size]
    return _ok({
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": page_items,
    })


def get_label(order_number: str) -> dict:
    """Simulate POST /api/Open/Label."""
    order = _find_order(order_number)
    if not order:
        return _err(f"订单 {order_number} 不存在 / Order not found")
    cust = order["customernumber"]
    url = mock_data.ORDER_LABELS.get(cust, "")
    if not url:
        return _err("标签尚未生成 / Label not yet generated")
    return _ok({"label_url": url, "format": "PDF"})


def get_express_info(order_number: str) -> dict:
    """Simulate POST /api/Open/Express."""
    order = _find_order(order_number)
    if not order:
        return _err(f"订单 {order_number} 不存在 / Order not found")
    cust = order["customernumber"]
    info = mock_data.EXPRESS_INFO.get(cust)
    if not info:
        return _err("暂无快递信息 / No express info available")
    return _ok(info)


# ====================================================================
# Tracking endpoints
# ====================================================================

def get_tracking(order_number: str) -> dict:
    """Simulate POST /api/Open/Track."""
    order = _find_order(order_number)
    if not order:
        return _err(f"订单 {order_number} 不存在 / Order not found")
    cust = order["customernumber"]
    events = mock_data.TRACKING_EVENTS.get(cust, [])
    current_status = events[-1]["status"] if events else "unknown"
    return _ok({
        "order_number": cust,
        "waybill_number": order["waybillnumber"],
        "current_status": current_status,
        "events": events,
    })


def get_order_annexes(order_number: str) -> dict:
    """Simulate POST /api/Open/orderAnnexs."""
    order = _find_order(order_number)
    if not order:
        return _err(f"订单 {order_number} 不存在 / Order not found")
    annexes = mock_data.ORDER_ANNEXES.get(order["customernumber"], [])
    return _ok(annexes)


def get_pickup_info(order_number: str) -> dict:
    """Simulate POST /api/Open/orderPickup."""
    order = _find_order(order_number)
    if not order:
        return _err(f"订单 {order_number} 不存在 / Order not found")
    info = mock_data.ORDER_PICKUPS.get(order["customernumber"])
    if not info:
        return _err("暂无提货信息 / No pickup info available")
    return _ok(info)


def get_order_volumes(order_number: str) -> dict:
    """Simulate POST /api/Open/orderVolume."""
    order = _find_order(order_number)
    if not order:
        return _err(f"订单 {order_number} 不存在 / Order not found")
    volumes = mock_data.ORDER_VOLUMES.get(order["customernumber"], [])
    return _ok(volumes)


# ====================================================================
# Pricing endpoints
# ====================================================================

def search_channel_price(countrycode: str = "", weight: str = "0") -> dict:
    """Simulate POST /api/Open/searchChannelPrice."""
    results = mock_data.CHANNEL_PRICES
    if countrycode:
        results = [p for p in results if p["countrycode"] == countrycode.upper()]
    if not results:
        return _ok({"channels": [], "msg": f"目的地 {countrycode} 暂无可用渠道 / No channels for {countrycode}"})
    # Deep-copy to avoid mutating shared source data
    results = copy.deepcopy(results)
    # Calculate estimate for each channel
    w = max(float(weight or "0"), 0.5)
    for r in results:
        first = float(r["first_weight_price"])
        cont = float(r["continued_weight_price"])
        base = first + max(w - 0.5, 0) * cont
        fuel = base * float(r["fuel_surcharge_rate"])
        r["estimated_total"] = f"{base + fuel:.2f}"
    return _ok({"channels": results})


def calculate_price(channelid: str, countrycode: str, weight: str, **kwargs: Any) -> dict:
    """Simulate POST /api/Open/Price."""
    match = [
        p for p in mock_data.CHANNEL_PRICES
        if p["channelid"] == channelid and p["countrycode"] == countrycode.upper()
    ]
    if not match:
        return _err(f"渠道 {channelid} 不支持 {countrycode} / Channel does not serve destination")
    p = match[0]
    w = max(float(weight or "0"), 0.5)
    first = float(p["first_weight_price"])
    cont = float(p["continued_weight_price"])
    base = first + max(w - 0.5, 0) * cont
    fuel = base * float(p["fuel_surcharge_rate"])
    return _ok({
        "channelid": channelid,
        "countrycode": countrycode,
        "weight": weight,
        "base_freight": f"{base:.2f}",
        "fuel_surcharge": f"{fuel:.2f}",
        "total": f"{base + fuel:.2f}",
        "currency": p["currency"],
        "transit_days": p["transit_days"],
    })


def get_order_fees(order_number: str) -> dict:
    """Simulate POST /api/Open/orderRecSheets."""
    order = _find_order(order_number)
    if not order:
        return _err(f"订单 {order_number} 不存在 / Order not found")
    fees = mock_data.ORDER_FEES.get(order["customernumber"], [])
    if not fees:
        return _err("暂无费用记录 / No fee records")
    return _ok(fees)


def get_order_amount(order_number: str) -> dict:
    """Simulate POST /api/Open/orderAmt."""
    order = _find_order(order_number)
    if not order:
        return _err(f"订单 {order_number} 不存在 / Order not found")
    amt = mock_data.ORDER_AMOUNTS.get(order["customernumber"])
    if not amt:
        return _err("暂无预扣信息 / No pre-deduction info")
    return _ok(amt)


# ====================================================================
# Reference data endpoints
# ====================================================================

def get_channels() -> dict:
    return _ok(mock_data.CHANNELS)

def get_destinations(channelid: str = "") -> dict:
    if channelid:
        ch = [c for c in mock_data.CHANNELS if c["channelid"] == channelid]
        if not ch:
            return _err(f"渠道 {channelid} 不存在 / Channel not found")
        codes = ch[0]["countrycodes"].split(",")
        filtered = [d for d in mock_data.DESTINATIONS if d["countrycode"] in codes]
        return _ok(filtered)
    return _ok(mock_data.DESTINATIONS)

def get_currencies() -> dict:
    return _ok(mock_data.CURRENCIES)

def get_product_types() -> dict:
    return _ok(mock_data.PRODUCT_TYPES)

def get_declaration_types() -> dict:
    return _ok(mock_data.DECLARATION_TYPES)

def get_customs_types() -> dict:
    return _ok(mock_data.CUSTOMS_TYPES)

def get_insurance_options() -> dict:
    return _ok(mock_data.INSURANCE_OPTIONS)

def get_terms_of_sale() -> dict:
    return _ok(mock_data.TERMS_OF_SALE)

def get_export_reasons() -> dict:
    return _ok(mock_data.EXPORT_REASONS)
