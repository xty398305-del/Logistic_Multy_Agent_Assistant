"""Deterministic order validators, task handlers, and explicit registration."""

from __future__ import annotations

import logging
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
from logistics_agent.tasking.executor import DeterministicTaskExecutor
from logistics_agent.tasking.models import StructuredTask
from logistics_agent.tools import call_mock

logger = logging.getLogger("logistics_agent.order_actions")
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


def _audit_execution(task: StructuredTask) -> None:
    """Keep trusted execution identity at the business-client boundary."""
    logger.info(
        "Executing structured order action",
        extra={
            "task_id": task.task_id,
            "action": task.action,
            "user_id": task.user_id,
            "tenant_id": task.tenant_id,
            "session_id": task.session_id,
            "idempotency_key": task.idempotency_key,
        },
    )


def _create_handler(task: StructuredTask) -> dict:
    _audit_execution(task)
    return call_mock(mock_client.create_order, task.parameters["payload"])


def _create_fba_handler(task: StructuredTask) -> dict:
    _audit_execution(task)
    return call_mock(mock_client.create_fba_order, task.parameters["payload"])


def _delete_handler(task: StructuredTask) -> dict:
    _audit_execution(task)
    return call_mock(mock_client.delete_waybill, task.parameters["order_number"])


def _waybill_handler(task: StructuredTask) -> dict:
    _audit_execution(task)
    return call_mock(mock_client.get_waybill_number, task.parameters["order_number"])


def _query_handler(task: StructuredTask) -> dict:
    _audit_execution(task)
    parameters = task.parameters
    return call_mock(
        mock_client.query_orders,
        page=parameters["page"],
        page_size=parameters["page_size"],
        status=parameters["status"],
        countrycode=parameters["country_code"],
    )


def _label_handler(task: StructuredTask) -> dict:
    _audit_execution(task)
    return call_mock(mock_client.get_label, task.parameters["order_number"])


def _express_handler(task: StructuredTask) -> dict:
    _audit_execution(task)
    return call_mock(mock_client.get_express_info, task.parameters["order_number"])


def _create_summary(parameters: Mapping[str, Any]) -> str:
    order = parameters["payload"]["datas"][0]["order"]
    return (
        f"Create order via {order['channelid']} to {order['countrycode']} for "
        f"{order['consigneename']} at {order['consigneecity']}."
    )


def _delete_summary(parameters: Mapping[str, Any]) -> str:
    return f"Permanently delete waybill/order {parameters['order_number']}."


def register_order_actions(executor: DeterministicTaskExecutor) -> None:
    """Register the order action whitelist explicitly at composition time."""
    executor.register(
        domain=ORDER_DOMAIN, action="create_order", handler=_create_handler,
        validator=_validate_create_order, requires_confirmation=True,
        summarizer=_create_summary,
    )
    executor.register(
        domain=ORDER_DOMAIN, action="create_fba_order", handler=_create_fba_handler,
        validator=_validate_create_fba_order, requires_confirmation=True,
        summarizer=_create_summary,
    )
    executor.register(
        domain=ORDER_DOMAIN, action="delete_waybill", handler=_delete_handler,
        validator=_validate_lookup, requires_confirmation=True,
        summarizer=_delete_summary,
    )
    executor.register(
        domain=ORDER_DOMAIN, action="get_waybill_number", handler=_waybill_handler,
        validator=_validate_lookup,
    )
    executor.register(
        domain=ORDER_DOMAIN, action="query_orders", handler=_query_handler,
        validator=_validate_query,
    )
    executor.register(
        domain=ORDER_DOMAIN, action="get_label", handler=_label_handler,
        validator=_validate_lookup,
    )
    executor.register(
        domain=ORDER_DOMAIN, action="get_express_info", handler=_express_handler,
        validator=_validate_lookup,
    )
