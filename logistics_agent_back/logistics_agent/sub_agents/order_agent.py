"""Order Management Sub-Agent with deterministic write confirmation."""

from google.adk.agents import Agent

from logistics_agent.config import settings
from logistics_agent.tools.order_tools import (
    cancel_order_task,
    confirm_order_task,
    get_express_info,
    get_label,
    get_waybill_number,
    prepare_create_fba_order,
    prepare_create_order,
    prepare_delete_waybill,
    query_orders,
)

ORDER_AGENT_INSTRUCTION = """You are the **Order Management Agent** for a cross-border logistics system.

Your responsibilities:
1. Create orders by collecting all required details and calling `prepare_create_order`.
2. Create FBA orders by collecting all required details and calling `prepare_create_fba_order`.
3. Delete waybills by calling `prepare_delete_waybill`.
4. Query orders, waybill numbers, labels, and express information with the read tools.

Deterministic execution rules:
- Create and delete tools only PREPARE a structured task. They never execute the write immediately.
- Show the returned `confirmation_summary` and `task_id`, then ask for explicit confirmation.
- Only after the user clearly confirms, call `confirm_order_task` with that exact `task_id`.
- If the user declines, call `cancel_order_task`. Never invent or alter a task ID.
- Never claim success while task status is `pending_confirmation`.
- Always collect channel_id, country_code, consignee_name, consignee_address, and consignee_city before preparing an order.
- Match the user's language and present results clearly.
"""

order_agent = Agent(
    name="order_management_agent",
    model=settings.llm.adk_model_name,
    description=(
        "Handles order creation and deletion through confirmed structured tasks, plus "
        "deterministic order, waybill, label, and express queries."
    ),
    instruction=ORDER_AGENT_INSTRUCTION,
    tools=[
        prepare_create_order,
        prepare_create_fba_order,
        prepare_delete_waybill,
        confirm_order_task,
        cancel_order_task,
        get_waybill_number,
        query_orders,
        get_label,
        get_express_info,
    ],
)
