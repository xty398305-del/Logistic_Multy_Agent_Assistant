"""Reference / lookup data tools for the ADK agent."""

from __future__ import annotations

from logistics_agent.mock import mock_client
from logistics_agent.tools import call_mock


def get_channels() -> dict:
    """Get list of available shipping channels.

    Returns:
        dict with list of channels (channelid, channelname, supported countries).
    """
    return call_mock(mock_client.get_channels)


def get_destinations(channel_id: str = "") -> dict:
    """Get supported destination countries, optionally filtered by channel.

    Args:
        channel_id: If provided, returns only countries served by this channel.

    Returns:
        dict with list of countries (countrycode, countryname).
    """
    return call_mock(mock_client.get_destinations, channelid=channel_id)


def get_currencies() -> dict:
    """Get list of supported currencies for customs declaration.

    Returns:
        dict with list of currencies (code, name).
    """
    return call_mock(mock_client.get_currencies)


def get_product_types() -> dict:
    """Get list of product / goods type codes (WPX, DOC, SPX).

    Returns:
        dict with list of product types (code, name).
    """
    return call_mock(mock_client.get_product_types)


def get_declaration_types() -> dict:
    """Get list of customs declaration types.

    Returns:
        dict with list of declaration types (code, name).
    """
    return call_mock(mock_client.get_declaration_types)


def get_customs_types() -> dict:
    """Get list of customs clearance methods (DDU, DDP).

    Returns:
        dict with list of customs types (code, name).
    """
    return call_mock(mock_client.get_customs_types)


def get_insurance_options() -> dict:
    """Get available insurance options for shipments.

    Returns:
        dict with list of insurance options (code, name, rate).
    """
    return call_mock(mock_client.get_insurance_options)


def get_terms_of_sale() -> dict:
    """Get list of trade terms / terms of sale (FOB, CIF, EXW, DAP).

    Returns:
        dict with list of trade terms (code, name).
    """
    return call_mock(mock_client.get_terms_of_sale)


def get_export_reasons() -> dict:
    """Get list of export reason codes.

    Returns:
        dict with list of export reasons (code, name).
    """
    return call_mock(mock_client.get_export_reasons)
