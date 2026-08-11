"""Order Management Sub-Agent with authenticated deterministic tools."""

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

ORDER_AGENT_INSTRUCTION = """You are the Order Management Agent.

- Use prepare tools for create/delete operations. They only create a pending structured task.
- Show the returned confirmation_summary and task_id to the user.
- Call confirm_order_task only after explicit confirmation; call cancel_order_task on refusal.
- Never claim a write succeeded while status is pending_confirmation.
- Collect channel_id, country_code, consignee_name, consignee_address, and consignee_city before preparing an order.
- Use read tools for order lists, waybill numbers, labels, and express information.
- All private order tools enforce identity and permissions through ADK ToolContext.
- Match the user's language and never invent a task ID.
"""

order_agent = Agent(
    name="order_management_agent",
    model=settings.llm.adk_model_name,
    description=(
        "Handles authenticated order creation/deletion through confirmed structured tasks, "
        "plus deterministic private order, waybill, label, and express queries."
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
