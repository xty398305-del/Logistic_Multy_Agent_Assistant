"""Order management tools for the ADK agent."""

from __future__ import annotations

from logistics_agent.mock import mock_client
from logistics_agent.tools import call_mock


def create_order(
    channel_id: str,
    country_code: str,
    consignee_name: str,
    consignee_address: str,
    consignee_city: str,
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
    """Create a new shipment order.

    Args:
        channel_id: Shipping channel ID (e.g. 'HK_TNT', 'SZ_DHL').
        country_code: Destination country ISO-2 code (e.g. 'US', 'DE').
        consignee_name: Recipient full name.
        consignee_address: Recipient address line 1.
        consignee_city: Recipient city.
        consignee_province: Recipient province / state.
        consignee_zipcode: Postal / ZIP code.
        consignee_phone: Phone number.
        consignee_email: Email address.
        item_name_cn: Chinese product name for customs declaration.
        item_name_en: English product name for customs declaration.
        item_quantity: Item quantity.
        item_price: Declared unit price (USD).
        item_weight: Item weight in kg.
        forecast_weight: Forecast total weight in kg.
        customer_number: Optional customer reference number.

    Returns:
        dict with success, message, and order data (systemnumber, waybillnumber, etc.).
    """
    payload = {
        "datas": [{
            "order": {
                "channelid": channel_id,
                "countrycode": country_code,
                "customernumber1": customer_number,
                "forecastweight": forecast_weight,
                "consigneename": consignee_name,
                "consigneeaddress1": consignee_address,
                "consigneecity": consignee_city,
                "consigneeprovince": consignee_province,
                "consigneezipcode": consignee_zipcode,
                "consigneetel": consignee_phone,
                "consigneeemail": consignee_email,
            },
            "volumes": [{"prerweight": forecast_weight}],
            "items": [{
                "cnname": item_name_cn,
                "enname": item_name_en,
                "quantity": item_quantity,
                "price": item_price,
                "weight": item_weight,
            }],
        }]
    }
    return call_mock(mock_client.create_order, payload)


def create_fba_order(
    channel_id: str,
    country_code: str,
    consignee_name: str,
    consignee_address: str,
    consignee_city: str,
    amazon_reference_id: str = "",
    fba_warehouse_code: str = "",
    forecast_weight: str = "1.0",
    item_name_cn: str = "FBA商品",
    item_name_en: str = "FBA Goods",
) -> dict:
    """Create an FBA (Fulfillment by Amazon) shipment order.

    Args:
        channel_id: Shipping channel ID.
        country_code: Destination country code.
        consignee_name: Recipient name (usually Amazon warehouse).
        consignee_address: Warehouse address.
        consignee_city: Warehouse city.
        amazon_reference_id: Amazon reference / shipment ID.
        fba_warehouse_code: FBA warehouse code.
        forecast_weight: Forecast weight in kg.
        item_name_cn: Chinese product name.
        item_name_en: English product name.

    Returns:
        dict with order creation result.
    """
    payload = {
        "datas": [{
            "order": {
                "channelid": channel_id,
                "countrycode": country_code,
                "customernumber1": amazon_reference_id,
                "customernumber2": fba_warehouse_code,
                "forecastweight": forecast_weight,
                "consigneename": consignee_name,
                "consigneeaddress1": consignee_address,
                "consigneecity": consignee_city,
            },
            "volumes": [{"prerweight": forecast_weight}],
            "items": [{"cnname": item_name_cn, "enname": item_name_en}],
        }]
    }
    return call_mock(mock_client.create_fba_order, payload)


def delete_waybill(order_number: str) -> dict:
    """Delete an existing waybill / shipment order.

    Args:
        order_number: Customer number, system number, or waybill number.

    Returns:
        dict with success status and message.
    """
    return call_mock(mock_client.delete_waybill, order_number)


def get_waybill_number(order_number: str) -> dict:
    """Retrieve the waybill number for an order.

    Args:
        order_number: Customer number or system number.

    Returns:
        dict with waybillnumber and shortnumber.
    """
    return call_mock(mock_client.get_waybill_number, order_number)


def query_orders(
    page: int = 1,
    page_size: int = 20,
    status: str = "",
    country_code: str = "",
) -> dict:
    """Query orders with pagination and optional filters.

    Args:
        page: Page number (1-based).
        page_size: Number of items per page.
        status: Filter by status (e.g. 'in_transit', 'delivered').
        country_code: Filter by destination country code.

    Returns:
        dict with paginated order list.
    """
    return call_mock(
        mock_client.query_orders,
        page=page,
        page_size=page_size,
        status=status,
        countrycode=country_code,
    )


def get_label(order_number: str) -> dict:
    """Get the shipping label URL for an order.

    Args:
        order_number: Customer number, system number, or waybill number.

    Returns:
        dict with label_url and format.
    """
    return call_mock(mock_client.get_label, order_number)


def get_express_info(order_number: str) -> dict:
    """Get last-mile express carrier info for an order.

    Args:
        order_number: Customer number, system number, or waybill number.

    Returns:
        dict with express_company, express_number, and express_url.
    """
    return call_mock(mock_client.get_express_info, order_number)
