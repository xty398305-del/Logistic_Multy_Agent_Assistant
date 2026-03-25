"""Pricing and fee calculation tools for the ADK agent."""

from __future__ import annotations

from logistics_agent.mock import mock_client
from logistics_agent.tools import call_mock


def search_channel_price(country_code: str, weight: str = "0.5") -> dict:
    """Search available shipping channels and prices for a destination.

    Args:
        country_code: Destination country ISO-2 code (e.g. 'US').
        weight: Package weight in kg.

    Returns:
        dict with list of channels, prices, transit days, and estimated totals.
    """
    return call_mock(mock_client.search_channel_price, countrycode=country_code, weight=weight)


def calculate_price(
    channel_id: str,
    country_code: str,
    weight: str,
) -> dict:
    """Calculate the exact shipping price for a specific channel and destination.

    Args:
        channel_id: Shipping channel ID (e.g. 'HK_TNT').
        country_code: Destination country code.
        weight: Package weight in kg.

    Returns:
        dict with base_freight, fuel_surcharge, total, currency, transit_days.
    """
    return call_mock(mock_client.calculate_price, channelid=channel_id, countrycode=country_code, weight=weight)


def get_order_fees(order_number: str) -> dict:
    """Get detailed fee breakdown for an existing order.

    Args:
        order_number: Customer number, system number, or waybill number.

    Returns:
        dict with itemized fee list (base, surcharges, total).
    """
    return call_mock(mock_client.get_order_fees, order_number)


def get_order_amount(order_number: str) -> dict:
    """Get the pre-deducted (withheld) amount for an order.

    Args:
        order_number: Customer number, system number, or waybill number.

    Returns:
        dict with amount and currency.
    """
    return call_mock(mock_client.get_order_amount, order_number)
