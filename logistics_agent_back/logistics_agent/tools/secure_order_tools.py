"""Session-bound wrappers for order write tools exposed to ADK."""

from __future__ import annotations

from google.adk.tools import ToolContext

from logistics_agent.tasking import task_executor
from logistics_agent.tools.order_tools import (
    ORDER_DOMAIN,
    get_express_info,
    get_label,
    get_waybill_number,
    query_orders,
)


def _identity(tool_context: ToolContext) -> tuple[str, str, str, set[str]]:
    state = tool_context.state
    return (
        str(state.get("auth_user_id", "")),
        str(state.get("auth_tenant_id", "")),
        str(state.get("auth_session_id", "")),
        set(state.get("auth_permissions", [])),
    )


def _forbidden(permission: str) -> dict:
    return {
        "status": "failed",
        "success": False,
        "message": f"Permission required: {permission}",
        "error_code": "TASK_FORBIDDEN",
    }


def _submit_write(action: str, parameters: dict, permission: str, tool_context: ToolContext) -> dict:
    user_id, tenant_id, session_id, permissions = _identity(tool_context)
    if not user_id or not session_id:
        return _forbidden("authenticated session")
    if "*" not in permissions and permission not in permissions:
        return _forbidden(permission)
    return task_executor.submit(
        domain=ORDER_DOMAIN,
        action=action,
        parameters=parameters,
        user_id=user_id,
        tenant_id=tenant_id,
        session_id=session_id,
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
    """Validate and prepare an order for explicit confirmation; does not create it."""
    parameters = {key: value for key, value in locals().items() if key != "tool_context"}
    return _submit_write("create_order", parameters, "order:create", tool_context)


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
    """Validate and prepare an FBA order for explicit confirmation."""
    parameters = {key: value for key, value in locals().items() if key != "tool_context"}
    return _submit_write("create_fba_order", parameters, "order:create", tool_context)


def prepare_delete_waybill(order_number: str, tool_context: ToolContext) -> dict:
    """Prepare a waybill deletion for explicit confirmation; does not delete it."""
    return _submit_write(
        "delete_waybill",
        {"order_number": order_number},
        "order:delete",
        tool_context,
    )


def confirm_order_task(task_id: str, tool_context: ToolContext) -> dict:
    """Confirm a pending task owned by the authenticated user and current session."""
    user_id, _, session_id, _ = _identity(tool_context)
    return task_executor.confirm(task_id, user_id=user_id, session_id=session_id)


def cancel_order_task(task_id: str, tool_context: ToolContext) -> dict:
    """Cancel a pending task owned by the authenticated user and current session."""
    user_id, _, session_id, _ = _identity(tool_context)
    return task_executor.cancel(task_id, user_id=user_id, session_id=session_id)


__all__ = [
    "prepare_create_order",
    "prepare_create_fba_order",
    "prepare_delete_waybill",
    "confirm_order_task",
    "cancel_order_task",
    "get_waybill_number",
    "query_orders",
    "get_label",
    "get_express_info",
]
