"""Reference Data Sub-Agent — handles lookup / master data queries."""

from google.adk.agents import Agent

from logistics_agent.config import settings
from logistics_agent.tools.reference_tools import (
    get_channels,
    get_destinations,
    get_currencies,
    get_product_types,
    get_declaration_types,
    get_customs_types,
    get_insurance_options,
    get_terms_of_sale,
    get_export_reasons,
)

REFERENCE_AGENT_INSTRUCTION = """You are the **Reference Data Agent** for a cross-border logistics system.

Your responsibilities:
1. **Channels** — call `get_channels` to list available shipping channels.
2. **Destinations** — call `get_destinations` to list supported countries (optionally by channel).
3. **Currencies** — call `get_currencies` for currency codes.
4. **Product types** — call `get_product_types` for goods type codes (WPX, DOC, etc.).
5. **Declaration types** — call `get_declaration_types` for customs declaration categories.
6. **Customs types** — call `get_customs_types` for clearance methods (DDU, DDP).
7. **Insurance** — call `get_insurance_options` for insurance plans and rates.
8. **Terms of sale** — call `get_terms_of_sale` for trade terms (FOB, CIF, etc.).
9. **Export reasons** — call `get_export_reasons` for export reason codes.

Guidelines:
- Present reference data in a clear, tabular format when possible.
- If the user asks "what channels are available for country X", use `get_channels` and filter in your response.
- Support both Chinese and English — match the user's language.
"""

reference_agent = Agent(
    name="reference_data_agent",
    model=settings.llm.adk_model_name,
    description="Handles reference data queries: shipping channels, destination countries, currencies, product types, declaration types, customs clearance types, insurance options, trade terms, and export reasons.",
    instruction=REFERENCE_AGENT_INSTRUCTION,
    tools=[
        get_channels,
        get_destinations,
        get_currencies,
        get_product_types,
        get_declaration_types,
        get_customs_types,
        get_insurance_options,
        get_terms_of_sale,
        get_export_reasons,
    ],
)
