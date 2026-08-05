"""Order tools backed by the deterministic structured-task gateway."""

from __future__ import annotations

from typing import Any, Dict, Mapping

from pydantic import BaseModel, Field

from logistics_agent.mock import mock_client
from logistics_agent.schemas.order import (
    CreateFBAOrderRequest,
    CreateOrderRequest,
    ItemInfo,
    OrderData,
    OrderRequestItem,
    VolumeInfo,
)
from logistics_agent.tasking import task_executor
from logistics_agent.tools import call_mock

ORDER_DOMAIN = "order"


class OrderLookupParams(BaseModel):
    order_number: str = Field(..., min_length=1, max_length=100)


class OrderQueryParams(BaseModel):
    page: int = Field(1, ge=1)
    page_size: int = Field(20, ge=1, le=200)
    status: str = Field("", max_length=50)
    country_code: str = Field("", max_length=2)


def _validate_create_order(parameters: Mapping[str, Any]) -> Dict[str, Any]:
    order = OrderData(
        channelid=parameters["channel_id"].strip().upper(),
        countrycode=parameters["country_code"].strip().upper(),
        customernumber1=parameters.get("customer_number", "").strip(),
        forecastweight=str(parameters.get("forecast_weight", "0.5")),
        consigneename=parameters["consignee_name"].strip(),
        consigneeaddress1=parameters["consignee_address"].strip(),
        consigneecity=parameters["consignee_city"].strip(),
        consigneeprovince=parameters.get("consignee_province", "").strip(),
        consigneezipcode=parameters.get("consignee_zipcode", "").strip(),
        consigneetel=parameters.get("consignee_phone", "").strip(),
        consigneeemail=parameters.get("consignee_email", "").strip(),
    )
    request = CreateOrderRequest(datas=[OrderRequestItem(
        order=order,
        volumes=[VolumeInfo(prerweight=order.forecastweight)],
        items=[ItemInfo(
            cnname=parameters.get("item_name_cn", "商品"),
            enname=parameters.get("item_name_en", "Goods"),
            quantity=str(parameters.get("item_quantity", "1")),
            price=str(parameters.get("item_price", "10.00")),
            weight=str(parameters.get("item_weight", "0.5")),
        )],
    )])
    if float(order.forecastweight) <= 0:
        raise ValueError("forecast_weight must be greater than 0")
    return {"payload": request.model_dump()}


def _validate_create_fba_order(parameters: Mapping[str, Any]) -> Dict[str, Any]:
    order = OrderData(
        channelid=parameters["channel_id"].strip().upper(),
        countrycode=parameters["country_code"].strip().upper(),
        customernumber1=parameters.get("amazon_reference_id", "").strip(),
        customernumber2=parameters.get("fba_warehouse_code", "").strip(),
        forecastweight=str(parameters.get("forecast_weight", "1.0")),
        consigneename=parameters["consignee_name"].strip(),
        consigneeaddress1=parameters["consignee_address"].strip(),
        consigneecity=parameters["consignee_city"].strip(),
    )
    request = CreateFBAOrderRequest(datas=[OrderRequestItem(
        order=order,
        volumes=[VolumeInfo(prerweight=order.forecastweight)],
        items=[ItemInfo(
            cnname=parameters.get("item_name_cn", "FBA商品"),
            enname=parameters.get("item_name_en", "FBA Goods"),
        )],
    )])
    if float(order.forecastweight) <= 0:
        raise ValueError("forecast_weight must be greater than 0")
    return {"payload": request.model_dump()}


def _validate_lookup(parameters: Mapping[str, Any]) -> Dict[str, Any]:
    return OrderLookupParams.model_validate(parameters).model_dump()


def _validate_query(parameters: Mapping[str, Any]) -> Dict[str, Any]:
    data = OrderQueryParams.model_validate(parameters).model_dump()
    data["country_code"] = data["country_code"].upper()
    return data


def _create_handler(p: Mapping[str, Any]) -> dict:
    return call_mock(mock_client.create_order, p["payload"])


def _create_fba_handler(p: Mapping[str, Any]) -> dict:
    return call_mock(mock_client.create_fba_order, p["payload"])


def _delete_handler(p: Mapping[str, Any]) -> dict:
    return call_mock(mock_client.delete_waybill, p["order_number"])


def _waybill_handler(p: Mapping[str, Any]) -> dict:
    return call_mock(mock_client.get_waybill_number, p["order_number"])


def _query_handler(p: Mapping[str, Any]) -> dict:
    return call_mock(mock_client.query_orders, page=p["page"], page_size=p["page_size"],
                     status=p["status"], countrycode=p["country_code"])


def _label_handler(p: Mapping[str, Any]) -> dict:
    return call_mock(mock_client.get_label, p["order_number"])


def _express_handler(p: Mapping[str, Any]) -> dict:
    return call_mock(mock_client.get_express_info, p["order_number"])


def _create_summary(p: Mapping[str, Any]) -> str:
    order = p["payload"]["datas"][0]["order"]
    return (f"Create order via {order['channelid']} to {order['countrycode']} for "
            f"{order['consigneename']} at {order['consigneecity']}.")


def _delete_summary(p: Mapping[str, Any]) -> str:
    return f"Permanently delete waybill/order {p['order_number']}."


task_executor.register(domain=ORDER_DOMAIN, action="create_order", handler=_create_handler,
                       validator=_validate_create_order, requires_confirmation=True,
                       summarizer=_create_summary)
task_executor.register(domain=ORDER_DOMAIN, action="create_fba_order", handler=_create_fba_handler,
                       validator=_validate_create_fba_order, requires_confirmation=True,
                       summarizer=_create_summary)
task_executor.register(domain=ORDER_DOMAIN, action="delete_waybill", handler=_delete_handler,
                       validator=_validate_lookup, requires_confirmation=True,
                       summarizer=_delete_summary)
task_executor.register(domain=ORDER_DOMAIN, action="get_waybill_number", handler=_waybill_handler,
                       validator=_validate_lookup)
task_executor.register(domain=ORDER_DOMAIN, action="query_orders", handler=_query_handler,
                       validator=_validate_query)
task_executor.register(domain=ORDER_DOMAIN, action="get_label", handler=_label_handler,
                       validator=_validate_lookup)
task_executor.register(domain=ORDER_DOMAIN, action="get_express_info", handler=_express_handler,
                       validator=_validate_lookup)


def prepare_create_order(
    channel_id: str, country_code: str, consignee_name: str,
    consignee_address: str, consignee_city: str, consignee_province: str = "",
    consignee_zipcode: str = "", consignee_phone: str = "",
    consignee_email: str = "", item_name_cn: str = "商品",
    item_name_en: str = "Goods", item_quantity: str = "1",
    item_price: str = "10.00", item_weight: str = "0.5",
    forecast_weight: str = "0.5", customer_number: str = "",
) -> dict:
    """Validate and prepare an order; never creates it until explicitly confirmed."""
    return task_executor.submit(domain=ORDER_DOMAIN, action="create_order", parameters=locals())


def prepare_create_fba_order(
    channel_id: str, country_code: str, consignee_name: str,
    consignee_address: str, consignee_city: str, amazon_reference_id: str = "",
    fba_warehouse_code: str = "", forecast_weight: str = "1.0",
    item_name_cn: str = "FBA商品", item_name_en: str = "FBA Goods",
) -> dict:
    """Validate and prepare an FBA order; execution requires confirmation."""
    return task_executor.submit(domain=ORDER_DOMAIN, action="create_fba_order", parameters=locals())


def prepare_delete_waybill(order_number: str) -> dict:
    """Prepare a delete command without deleting anything until confirmation."""
    return task_executor.submit(domain=ORDER_DOMAIN, action="delete_waybill",
                                parameters={"order_number": order_number})


def confirm_order_task(task_id: str) -> dict:
    """Execute one previously prepared order task after explicit user confirmation."""
    return task_executor.confirm(task_id)


def cancel_order_task(task_id: str) -> dict:
    """Cancel one pending order task without executing it."""
    return task_executor.cancel(task_id)


def get_waybill_number(order_number: str) -> dict:
    """Retrieve a waybill number through the validated deterministic task layer."""
    return task_executor.submit(domain=ORDER_DOMAIN, action="get_waybill_number",
                                parameters={"order_number": order_number})


def query_orders(page: int = 1, page_size: int = 20, status: str = "",
                 country_code: str = "") -> dict:
    """Query orders through validated pagination and deterministic dispatch."""
    return task_executor.submit(domain=ORDER_DOMAIN, action="query_orders", parameters=locals())


def get_label(order_number: str) -> dict:
    """Retrieve a shipping label through the deterministic task layer."""
    return task_executor.submit(domain=ORDER_DOMAIN, action="get_label",
                                parameters={"order_number": order_number})


def get_express_info(order_number: str) -> dict:
    """Retrieve last-mile express details through the deterministic task layer."""
    return task_executor.submit(domain=ORDER_DOMAIN, action="get_express_info",
                                parameters={"order_number": order_number})
