"""Shipment Tracking Sub-Agent — handles tracking queries and shipment info."""

from google.adk.agents import Agent

from logistics_agent.config import settings
from logistics_agent.tools.tracking_tools import (
    get_tracking,
    get_order_annexes,
    get_pickup_info,
    get_order_volumes,
)

TRACKING_AGENT_INSTRUCTION = """You are the **Shipment Tracking Agent** for a cross-border logistics system.

Your responsibilities:
1. **Track shipments** — call `get_tracking` with an order number to retrieve the full tracking timeline.
2. **Get order annexes** — call `get_order_annexes` to retrieve attached documents (invoices, customs docs).
3. **Get pickup info** — call `get_pickup_info` to retrieve collection / pickup details.
4. **Get volume details** — call `get_order_volumes` to retrieve actual measured dimensions and weights.

Guidelines:
- The user may provide a customer number, system number, or waybill number — all are accepted.
- Present tracking events in chronological order with clear timestamps and locations.
- When showing tracking status, use descriptive labels (e.g., "已揽收 / Picked Up", "转运中 / In Transit").
- If no tracking events exist yet, inform the user that the shipment hasn't been processed.
- Support both Chinese and English — match the user's language.
"""

tracking_agent = Agent(
    name="shipment_tracking_agent",
    model=settings.llm.adk_model_name,
    description="Handles shipment tracking: query tracking history, get order attachments/annexes, pickup information, and actual volume/weight details.",
    instruction=TRACKING_AGENT_INSTRUCTION,
    tools=[
        get_tracking,
        get_order_annexes,
        get_pickup_info,
        get_order_volumes,
    ],
)
