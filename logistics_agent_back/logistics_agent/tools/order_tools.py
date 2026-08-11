"""The single ADK-facing tool module for private order operations."""

from __future__ import annotations

from typing import Any

from google.adk.tools import ToolContext

from logistics_agent.tasking import task_executor
from logistics_agent.tools.order_actions import ORDER_DOMAIN
from logistics_agent.tools.tool_security import (
    ToolAuthorizationError,
    ToolIdentity,
    authorization_error_result,
    get_tool_identity,
    require_tool_permission,
)


def _authorized_identity(tool_context: ToolContext, permission: str) -> ToolIdentity | dict:
    try:
        identity = get_tool_identity(tool_context)
        require_tool_permission(identity, permission)
        return identity
    except ToolAuthorizationError as exc:
        return authorization_error_result(exc)


def _parameters(local_values: dict[str, Any]) -> dict[str, Any]:
    """Remove ADK/runtime-only values before deterministic validation."""
    return {
        key: value
        for key, value in local_values.items()
        if key not in {"tool_context", "identity"}
    }


def _submit(
    *,
    action: str,
    parameters: dict[str, Any],
    permission: str,
    tool_context: ToolContext,
) -> dict:
    identity = _authorized_identity(tool_context, permission)
    if isinstance(identity, dict):
        return identity
    return task_executor.submit(
        domain=ORDER_DOMAIN,
        action=action,
        parameters=parameters,
        user_id=identity.user_id,
        tenant_id=identity.tenant_id,
        session_id=identity.session_id,
    )


def prepare_create_order(
    channel_id: str,
    country_code: str,
    consignee_name: str,
    consignee_address: str,
    consignee_city: str,
    tool_context: ToolContext,
    consignee_province: str = "",
    consignee_zipcode: str = "",
    consignee_phone: str = "",
    consignee_email: str = "",
    item_name_cn: str = "商品",
    item_name_en: str = "Goods",
    item_quantity: str = "1",
    item_price: str = "10.00",
    item_weight: str = "0.5",
    forecast_weight: str = "0.5",
    customer_number: str = "",
) -> dict:
    """Validate and prepare an order; never creates it until explicitly confirmed."""
    return _submit(
        action="create_order",
        parameters=_parameters(locals()),
        permission="order:create",
        tool_context=tool_context,
    )


def prepare_create_fba_order(
    channel_id: str,
    country_code: str,
    consignee_name: str,
    consignee_address: str,
    consignee_city: str,
    tool_context: ToolContext,
    amazon_reference_id: str = "",
    fba_warehouse_code: str = "",
    forecast_weight: str = "1.0",
    item_name_cn: str = "FBA商品",
    item_name_en: str = "FBA Goods",
) -> dict:
    """Validate and prepare an FBA order; execution requires confirmation."""
    return _submit(
        action="create_fba_order",
        parameters=_parameters(locals()),
        permission="order:create",
        tool_context=tool_context,
    )


def prepare_delete_waybill(order_number: str, tool_context: ToolContext) -> dict:
    """Prepare a delete command without deleting anything until confirmation."""
    return _submit(
        action="delete_waybill",
        parameters={"order_number": order_number},
        permission="order:delete",
        tool_context=tool_context,
    )


def confirm_order_task(task_id: str, tool_context: ToolContext) -> dict:
    """Confirm a pending task belonging to the authenticated user and session."""
    try:
        identity = get_tool_identity(tool_context)
    except ToolAuthorizationError as exc:
        return authorization_error_result(exc)
    return task_executor.confirm(
        task_id,
        user_id=identity.user_id,
        session_id=identity.session_id,
    )


def cancel_order_task(task_id: str, tool_context: ToolContext) -> dict:
    """Cancel a pending task belonging to the authenticated user and session."""
    try:
        identity = get_tool_identity(tool_context)
    except ToolAuthorizationError as exc:
        return authorization_error_result(exc)
    return task_executor.cancel(
        task_id,
        user_id=identity.user_id,
        session_id=identity.session_id,
    )


def get_waybill_number(order_number: str, tool_context: ToolContext) -> dict:
    """Retrieve a waybill number after enforcing private-order read permission."""
    return _submit(
        action="get_waybill_number",
        parameters={"order_number": order_number},
        permission="order:read",
        tool_context=tool_context,
    )


def query_orders(
    tool_context: ToolContext,
    page: int = 1,
    page_size: int = 20,
    status: str = "",
    country_code: str = "",
) -> dict:
    """Query tenant-private orders after enforcing order read permission."""
    return _submit(
        action="query_orders",
        parameters=_parameters(locals()),
        permission="order:read",
        tool_context=tool_context,
    )


def get_label(order_number: str, tool_context: ToolContext) -> dict:
    """Retrieve a private shipping label after enforcing order read permission."""
    return _submit(
        action="get_label",
        parameters={"order_number": order_number},
        permission="order:read",
        tool_context=tool_context,
    )


def get_express_info(order_number: str, tool_context: ToolContext) -> dict:
    """Retrieve private express details after enforcing order read permission."""
    return _submit(
        action="get_express_info",
        parameters={"order_number": order_number},
        permission="order:read",
        tool_context=tool_context,
    )
