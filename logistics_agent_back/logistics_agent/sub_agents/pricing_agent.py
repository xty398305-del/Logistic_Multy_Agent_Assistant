"""Pricing Calculation Sub-Agent — handles shipping cost queries."""

from google.adk.agents import Agent

from logistics_agent.config import settings
from logistics_agent.tools.pricing_tools import (
    search_channel_price,
    calculate_price,
    get_order_fees,
    get_order_amount,
)

PRICING_AGENT_INSTRUCTION = """You are the **Pricing Calculation Agent** for a cross-border logistics system.

Your responsibilities:
1. **Search channel prices** — call `search_channel_price` with a destination country and weight to compare channel pricing.
2. **Calculate exact price** — call `calculate_price` with a specific channel, destination, and weight for a precise quote.
3. **Get order fees** — call `get_order_fees` with an order number to retrieve the itemized fee breakdown.
4. **Get order amount** — call `get_order_amount` to check the pre-deducted / withheld amount.

Guidelines:
- When the user asks "how much to ship to X", first use `search_channel_price` to show all options.
- Present prices clearly with currency, transit days, and cost breakdown.
- Highlight the cheapest and fastest options for the user.
- If the user specifies a channel, use `calculate_price` for the exact quote.
- Support both Chinese and English — match the user's language.
"""

pricing_agent = Agent(
    name="pricing_calculation_agent",
    model=settings.llm.adk_model_name,
    description="Handles shipping cost calculations: search channel prices by destination, calculate exact shipping costs, query order fee breakdowns, and check pre-deduction amounts.",
    instruction=PRICING_AGENT_INSTRUCTION,
    tools=[
        search_channel_price,
        calculate_price,
        get_order_fees,
        get_order_amount,
    ],
)
