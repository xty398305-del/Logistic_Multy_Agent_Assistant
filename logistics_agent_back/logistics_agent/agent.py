"""Root ADK agent and explicit application composition."""

from google.adk.agents import Agent

from logistics_agent.config import settings
from logistics_agent.tasking import task_executor
from logistics_agent.tools.order_actions import register_order_actions

# Register the deterministic action whitelist explicitly. Tool-module imports
# are now side-effect free and only expose functions to ADK.
register_order_actions(task_executor)

from logistics_agent.sub_agents import (  # noqa: E402
    order_agent,
    pricing_agent,
    reference_agent,
    tracking_agent,
)

ROOT_AGENT_INSTRUCTION = """You are the Logistics AI Assistant for a cross-border logistics platform.

You coordinate four specialised sub-agents and do not call business tools directly.

- Order creation/deletion/query, waybill, labels, express info: order_management_agent
- Shipment status, tracking, annex, pickup, volume: shipment_tracking_agent
- Shipping price, fee and amount calculation: pricing_calculation_agent
- Channels, destinations and public reference data: reference_data_agent

Understand the request before delegating, ask for missing critical information,
decompose multi-domain requests, match the user's language, and explain errors clearly.
"""

root_agent = Agent(
    name="logistics_orchestrator",
    model=settings.llm.adk_model_name,
    description=(
        "Root orchestrator for order, tracking, pricing, and reference-data agents "
        "in a cross-border logistics system."
    ),
    instruction=ROOT_AGENT_INSTRUCTION,
    sub_agents=[order_agent, tracking_agent, pricing_agent, reference_agent],
)
