"""Comprehensive mock data for T6 logistics API simulation.

All data follows the exact JSON structures defined in the T6 API documentation.
"""

from __future__ import annotations

import itertools

# ============================================================================
# Shipping Channels
# ============================================================================

CHANNELS = [
    {"channelid": "HK_TNT", "channelname": "香港TNT快递", "channelname_en": "HK TNT Express", "countrycodes": "US,GB,DE,FR,RU,JP,AU,CA,IT,ES"},
    {"channelid": "SZ_DHL", "channelname": "深圳DHL快递", "channelname_en": "Shenzhen DHL Express", "countrycodes": "US,GB,DE,FR,JP,AU,CA,KR,SG"},
    {"channelid": "GZ_FEDEX", "channelname": "广州FedEx经济", "channelname_en": "Guangzhou FedEx Economy", "countrycodes": "US,GB,DE,AU,CA,MX,BR"},
    {"channelid": "CN_EMS", "channelname": "中国EMS国际", "channelname_en": "China EMS International", "countrycodes": "US,GB,DE,FR,RU,JP,AU,CA,KR,SG,MY,TH"},
    {"channelid": "YT_EXPRESS", "channelname": "圆通国际", "channelname_en": "YTO International", "countrycodes": "US,RU,AU,MY,TH,SG,ID,PH"},
]

# ============================================================================
# Mock Orders  (5+ countries)
# ============================================================================

ORDERS = {
    "T620200611-1001": {
        "systemnumber": "SYS20200611001",
        "customernumber": "T620200611-1001",
        "waybillnumber": "TNT7890123456",
        "shortnumber": "T001",
        "channelid": "HK_TNT",
        "countrycode": "RU",
        "status": "delivered",
        "forecastweight": "1.54",
        "consigneename": "Nwabisa Mkaka",
        "consigneecity": "Khamis Mushait",
        "createtime": "2025-06-11 10:30:00",
    },
    "T620200715-2002": {
        "systemnumber": "SYS20200715002",
        "customernumber": "T620200715-2002",
        "waybillnumber": "DHL5678901234",
        "shortnumber": "T002",
        "channelid": "SZ_DHL",
        "countrycode": "US",
        "status": "in_transit",
        "forecastweight": "3.20",
        "consigneename": "John Smith",
        "consigneecity": "Los Angeles",
        "createtime": "2025-07-15 14:20:00",
    },
    "T620200820-3003": {
        "systemnumber": "SYS20200820003",
        "customernumber": "T620200820-3003",
        "waybillnumber": "FEDEX345678901",
        "shortnumber": "T003",
        "channelid": "GZ_FEDEX",
        "countrycode": "DE",
        "status": "customs_clearing",
        "forecastweight": "5.00",
        "consigneename": "Hans Mueller",
        "consigneecity": "Berlin",
        "createtime": "2025-08-20 09:15:00",
    },
    "T620200905-4004": {
        "systemnumber": "SYS20200905004",
        "customernumber": "T620200905-4004",
        "waybillnumber": "EMS1234567890CN",
        "shortnumber": "T004",
        "channelid": "CN_EMS",
        "countrycode": "JP",
        "status": "in_transit",
        "forecastweight": "0.85",
        "consigneename": "田中太郎",
        "consigneecity": "Tokyo",
        "createtime": "2025-09-05 16:45:00",
    },
    "T620201010-5005": {
        "systemnumber": "SYS20201010005",
        "customernumber": "T620201010-5005",
        "waybillnumber": "YT9876543210",
        "shortnumber": "T005",
        "channelid": "YT_EXPRESS",
        "countrycode": "AU",
        "status": "pending",
        "forecastweight": "2.10",
        "consigneename": "Emily Brown",
        "consigneecity": "Sydney",
        "createtime": "2025-10-10 11:00:00",
    },
    "T620201112-6006": {
        "systemnumber": "SYS20201112006",
        "customernumber": "T620201112-6006",
        "waybillnumber": "DHL1122334455",
        "shortnumber": "T006",
        "channelid": "SZ_DHL",
        "countrycode": "GB",
        "status": "picked_up",
        "forecastweight": "4.30",
        "consigneename": "James Wilson",
        "consigneecity": "London",
        "createtime": "2025-11-12 08:30:00",
    },
}

# ============================================================================
# Tracking Timelines
# ============================================================================

TRACKING_EVENTS: dict[str, list[dict]] = {
    # Delivered order — full timeline
    "T620200611-1001": [
        {"timestamp": "2025-06-11 10:30:00", "location": "Shenzhen, CN", "status": "order_created", "description": "订单已创建 / Order created"},
        {"timestamp": "2025-06-12 08:00:00", "location": "Shenzhen, CN", "status": "picked_up", "description": "包裹已揽收 / Package picked up"},
        {"timestamp": "2025-06-12 22:00:00", "location": "Hong Kong, HK", "status": "departed_origin", "description": "已离开始发地 / Departed origin hub"},
        {"timestamp": "2025-06-14 06:00:00", "location": "Moscow, RU", "status": "arrived_destination", "description": "已到达目的地 / Arrived at destination country"},
        {"timestamp": "2025-06-14 14:00:00", "location": "Moscow, RU", "status": "customs_cleared", "description": "已完成清关 / Customs cleared"},
        {"timestamp": "2025-06-15 09:00:00", "location": "Khamis Mushait, RU", "status": "out_for_delivery", "description": "派送中 / Out for delivery"},
        {"timestamp": "2025-06-15 14:30:00", "location": "Khamis Mushait, RU", "status": "delivered", "description": "已签收 / Delivered"},
    ],
    # In-transit order
    "T620200715-2002": [
        {"timestamp": "2025-07-15 14:20:00", "location": "Shenzhen, CN", "status": "order_created", "description": "订单已创建 / Order created"},
        {"timestamp": "2025-07-16 09:00:00", "location": "Shenzhen, CN", "status": "picked_up", "description": "包裹已揽收 / Package picked up"},
        {"timestamp": "2025-07-16 23:00:00", "location": "Shenzhen, CN", "status": "departed_origin", "description": "已离开始发地 / Departed origin hub"},
        {"timestamp": "2025-07-18 12:00:00", "location": "Anchorage, US", "status": "in_transit", "description": "转运中 / In transit via hub"},
    ],
    # Customs clearing
    "T620200820-3003": [
        {"timestamp": "2025-08-20 09:15:00", "location": "Guangzhou, CN", "status": "order_created", "description": "订单已创建 / Order created"},
        {"timestamp": "2025-08-21 07:00:00", "location": "Guangzhou, CN", "status": "picked_up", "description": "包裹已揽收 / Package picked up"},
        {"timestamp": "2025-08-21 20:00:00", "location": "Guangzhou, CN", "status": "departed_origin", "description": "已离开始发地 / Departed origin hub"},
        {"timestamp": "2025-08-23 05:00:00", "location": "Frankfurt, DE", "status": "arrived_destination", "description": "已到达目的地 / Arrived at destination"},
        {"timestamp": "2025-08-23 10:00:00", "location": "Frankfurt, DE", "status": "customs_clearing", "description": "清关中 / Customs clearing in progress"},
    ],
    # In-transit (JP)
    "T620200905-4004": [
        {"timestamp": "2025-09-05 16:45:00", "location": "Shenzhen, CN", "status": "order_created", "description": "订单已创建 / Order created"},
        {"timestamp": "2025-09-06 10:00:00", "location": "Shenzhen, CN", "status": "picked_up", "description": "包裹已揽收 / Package picked up"},
        {"timestamp": "2025-09-07 08:00:00", "location": "Shanghai, CN", "status": "in_transit", "description": "转运中 / In transit"},
    ],
    # Pending (AU)
    "T620201010-5005": [
        {"timestamp": "2025-10-10 11:00:00", "location": "Shenzhen, CN", "status": "order_created", "description": "订单已创建 / Order created"},
    ],
    # Picked up (GB)
    "T620201112-6006": [
        {"timestamp": "2025-11-12 08:30:00", "location": "Shenzhen, CN", "status": "order_created", "description": "订单已创建 / Order created"},
        {"timestamp": "2025-11-13 09:00:00", "location": "Shenzhen, CN", "status": "picked_up", "description": "包裹已揽收 / Package picked up"},
    ],
}

# ============================================================================
# Pricing Data
# ============================================================================

CHANNEL_PRICES = [
    {"channelid": "HK_TNT", "channelname": "香港TNT快递", "countrycode": "US", "first_weight_price": "128.00", "continued_weight_price": "38.00", "currency": "CNY", "transit_days": "5-7", "fuel_surcharge_rate": "0.12"},
    {"channelid": "HK_TNT", "channelname": "香港TNT快递", "countrycode": "RU", "first_weight_price": "135.00", "continued_weight_price": "42.00", "currency": "CNY", "transit_days": "7-10", "fuel_surcharge_rate": "0.12"},
    {"channelid": "SZ_DHL", "channelname": "深圳DHL快递", "countrycode": "US", "first_weight_price": "145.00", "continued_weight_price": "35.00", "currency": "CNY", "transit_days": "3-5", "fuel_surcharge_rate": "0.15"},
    {"channelid": "SZ_DHL", "channelname": "深圳DHL快递", "countrycode": "GB", "first_weight_price": "150.00", "continued_weight_price": "40.00", "currency": "CNY", "transit_days": "3-5", "fuel_surcharge_rate": "0.15"},
    {"channelid": "GZ_FEDEX", "channelname": "广州FedEx经济", "countrycode": "US", "first_weight_price": "98.00", "continued_weight_price": "28.00", "currency": "CNY", "transit_days": "7-12", "fuel_surcharge_rate": "0.10"},
    {"channelid": "GZ_FEDEX", "channelname": "广州FedEx经济", "countrycode": "DE", "first_weight_price": "105.00", "continued_weight_price": "30.00", "currency": "CNY", "transit_days": "8-12", "fuel_surcharge_rate": "0.10"},
    {"channelid": "CN_EMS", "channelname": "中国EMS国际", "countrycode": "JP", "first_weight_price": "75.00", "continued_weight_price": "18.00", "currency": "CNY", "transit_days": "5-8", "fuel_surcharge_rate": "0.00"},
    {"channelid": "YT_EXPRESS", "channelname": "圆通国际", "countrycode": "AU", "first_weight_price": "60.00", "continued_weight_price": "15.00", "currency": "CNY", "transit_days": "10-15", "fuel_surcharge_rate": "0.05"},
]

# ============================================================================
# Reference / Lookup Data
# ============================================================================

CURRENCIES = [
    {"code": "USD", "name": "美元 / US Dollar"},
    {"code": "CNY", "name": "人民币 / Chinese Yuan"},
    {"code": "EUR", "name": "欧元 / Euro"},
    {"code": "GBP", "name": "英镑 / British Pound"},
    {"code": "JPY", "name": "日元 / Japanese Yen"},
    {"code": "AUD", "name": "澳元 / Australian Dollar"},
    {"code": "RUB", "name": "卢布 / Russian Ruble"},
    {"code": "CAD", "name": "加元 / Canadian Dollar"},
]

PRODUCT_TYPES = [
    {"code": "WPX", "name": "包裹 / Parcel"},
    {"code": "DOC", "name": "文件 / Document"},
    {"code": "SPX", "name": "特殊物品 / Special Goods"},
]

DECLARATION_TYPES = [
    {"code": "P", "name": "个人物品 / Personal Effects"},
    {"code": "S", "name": "商业样品 / Commercial Sample"},
    {"code": "G", "name": "礼品 / Gift"},
    {"code": "M", "name": "商品 / Merchandise"},
    {"code": "R", "name": "退回修理品 / Return for Repair"},
]

CUSTOMS_TYPES = [
    {"code": "DDU", "name": "未完税交货 / Delivered Duty Unpaid"},
    {"code": "DDP", "name": "完税交货 / Delivered Duty Paid"},
]

INSURANCE_OPTIONS = [
    {"code": "0", "name": "不投保 / No Insurance", "rate": "0.00"},
    {"code": "1", "name": "基础保险 / Basic Insurance", "rate": "2.00"},
    {"code": "2", "name": "全额保险 / Full Coverage", "rate": "5.00"},
]

TERMS_OF_SALE = [
    {"code": "FOB", "name": "离岸价 / Free On Board"},
    {"code": "CIF", "name": "到岸价 / Cost, Insurance & Freight"},
    {"code": "EXW", "name": "工厂交货 / Ex Works"},
    {"code": "DAP", "name": "目的地交货 / Delivered at Place"},
]

EXPORT_REASONS = [
    {"code": "P", "name": "永久出口 / Permanent"},
    {"code": "T", "name": "临时出口 / Temporary"},
    {"code": "R", "name": "退回 / Return"},
    {"code": "M", "name": "维修 / Repair"},
]

DESTINATIONS = [
    {"countrycode": "US", "countryname": "美国 / United States"},
    {"countrycode": "GB", "countryname": "英国 / United Kingdom"},
    {"countrycode": "DE", "countryname": "德国 / Germany"},
    {"countrycode": "FR", "countryname": "法国 / France"},
    {"countrycode": "RU", "countryname": "俄罗斯 / Russia"},
    {"countrycode": "JP", "countryname": "日本 / Japan"},
    {"countrycode": "AU", "countryname": "澳大利亚 / Australia"},
    {"countrycode": "CA", "countryname": "加拿大 / Canada"},
    {"countrycode": "KR", "countryname": "韩国 / South Korea"},
    {"countrycode": "SG", "countryname": "新加坡 / Singapore"},
    {"countrycode": "MY", "countryname": "马来西亚 / Malaysia"},
    {"countrycode": "TH", "countryname": "泰国 / Thailand"},
    {"countrycode": "MX", "countryname": "墨西哥 / Mexico"},
    {"countrycode": "BR", "countryname": "巴西 / Brazil"},
    {"countrycode": "IT", "countryname": "意大利 / Italy"},
    {"countrycode": "ES", "countryname": "西班牙 / Spain"},
]

# ============================================================================
# Order Annexes
# ============================================================================

ORDER_ANNEXES: dict[str, list[dict]] = {
    "T620200611-1001": [
        {"file_name": "invoice_T001.pdf", "file_url": "https://mock.example.com/files/invoice_T001.pdf", "file_type": "invoice", "upload_time": "2025-06-11 10:35:00"},
        {"file_name": "customs_T001.pdf", "file_url": "https://mock.example.com/files/customs_T001.pdf", "file_type": "customs_doc", "upload_time": "2025-06-11 10:36:00"},
    ],
    "T620200715-2002": [
        {"file_name": "invoice_T002.pdf", "file_url": "https://mock.example.com/files/invoice_T002.pdf", "file_type": "invoice", "upload_time": "2025-07-15 14:25:00"},
    ],
}

# ============================================================================
# Pickup Info
# ============================================================================

ORDER_PICKUPS: dict[str, dict] = {
    "T620200611-1001": {"pickup_date": "2025-06-12", "pickup_time": "08:00-12:00", "pickup_location": "深圳市南山区科技园 / Nanshan Tech Park, Shenzhen", "handler": "王师傅 / Driver Wang", "notes": "已上门取件 / Picked up at door"},
    "T620200715-2002": {"pickup_date": "2025-07-16", "pickup_time": "09:00-12:00", "pickup_location": "深圳市福田区华强北 / Huaqiangbei, Futian, Shenzhen", "handler": "李师傅 / Driver Li", "notes": ""},
}

# ============================================================================
# Volume Details
# ============================================================================

ORDER_VOLUMES: dict[str, list[dict]] = {
    "T620200611-1001": [
        {"child_number": "CH-85120-1001", "actual_weight": "1.60", "actual_length": "52", "actual_width": "48", "actual_height": "50", "volumetric_weight": "2.50"},
    ],
    "T620200715-2002": [
        {"child_number": "CH-90200-2001", "actual_weight": "3.25", "actual_length": "60", "actual_width": "40", "actual_height": "35", "volumetric_weight": "1.68"},
        {"child_number": "CH-90200-2002", "actual_weight": "1.80", "actual_length": "30", "actual_width": "25", "actual_height": "20", "volumetric_weight": "0.30"},
    ],
}

# ============================================================================
# Order Fee Details (orderRecSheets)
# ============================================================================

ORDER_FEES: dict[str, list[dict]] = {
    "T620200611-1001": [
        {"fee_type": "base_freight", "fee_name": "基础运费 / Base Freight", "amount": "219.00", "currency": "CNY"},
        {"fee_type": "fuel_surcharge", "fee_name": "燃油附加费 / Fuel Surcharge", "amount": "26.28", "currency": "CNY"},
        {"fee_type": "total", "fee_name": "合计 / Total", "amount": "245.28", "currency": "CNY"},
    ],
    "T620200715-2002": [
        {"fee_type": "base_freight", "fee_name": "基础运费 / Base Freight", "amount": "252.00", "currency": "CNY"},
        {"fee_type": "fuel_surcharge", "fee_name": "燃油附加费 / Fuel Surcharge", "amount": "37.80", "currency": "CNY"},
        {"fee_type": "remote_area", "fee_name": "偏远附加费 / Remote Area Surcharge", "amount": "50.00", "currency": "CNY"},
        {"fee_type": "total", "fee_name": "合计 / Total", "amount": "339.80", "currency": "CNY"},
    ],
}

# ============================================================================
# Order Pre-deduction Amount (orderAmt)
# ============================================================================

ORDER_AMOUNTS: dict[str, dict] = {
    "T620200611-1001": {"amount": "245.28", "currency": "CNY"},
    "T620200715-2002": {"amount": "339.80", "currency": "CNY"},
    "T620200820-3003": {"amount": "265.50", "currency": "CNY"},
    "T620200905-4004": {"amount": "93.00", "currency": "CNY"},
    "T620201010-5005": {"amount": "76.50", "currency": "CNY"},
    "T620201112-6006": {"amount": "310.00", "currency": "CNY"},
}

# ============================================================================
# Labels & Express Info
# ============================================================================

ORDER_LABELS: dict[str, str] = {
    "T620200611-1001": "https://mock.example.com/labels/label_SYS20200611001.pdf",
    "T620200715-2002": "https://mock.example.com/labels/label_SYS20200715002.pdf",
    "T620200820-3003": "https://mock.example.com/labels/label_SYS20200820003.pdf",
}

EXPRESS_INFO: dict[str, dict] = {
    "T620200611-1001": {"express_company": "TNT Express", "express_number": "TNT7890123456", "express_url": "https://www.tnt.com/track/TNT7890123456"},
    "T620200715-2002": {"express_company": "DHL Express", "express_number": "DHL5678901234", "express_url": "https://www.dhl.com/track/DHL5678901234"},
}

# ============================================================================
# Auto-increment counter for new orders
# ============================================================================

_order_counter = itertools.count(7001)


def next_order_id() -> int:
    """Return an incrementing order ID for newly created mock orders (thread-safe)."""
    return next(_order_counter)
