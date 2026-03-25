"""Shipment tracking tools for the ADK agent."""

from __future__ import annotations

from logistics_agent.mock import mock_client
from logistics_agent.tools import call_mock


def get_tracking(order_number: str) -> dict:
    """Get full tracking history for a shipment.

    Args:
        order_number: Customer number, system number, or waybill number.

    Returns:
        dict with order_number, waybill_number, current_status, and events list.
    """
    return call_mock(mock_client.get_tracking, order_number)


def get_order_annexes(order_number: str) -> dict:
    """Get attachment / annex files for an order.

    Args:
        order_number: Customer number, system number, or waybill number.

    Returns:
        dict with list of annex files (name, url, type, upload_time).
    """
    return call_mock(mock_client.get_order_annexes, order_number)


def get_pickup_info(order_number: str) -> dict:
    """Get pickup / collection details for an order.

    Args:
        order_number: Customer number, system number, or waybill number.

    Returns:
        dict with pickup_date, pickup_time, pickup_location, handler, notes.
    """
    return call_mock(mock_client.get_pickup_info, order_number)


def get_order_volumes(order_number: str) -> dict:
    """Get actual measured volume and weight details for an order's packages.

    Args:
        order_number: Customer number, system number, or waybill number.

    Returns:
        dict with list of volume details per package.
    """
    return call_mock(mock_client.get_order_volumes, order_number)
