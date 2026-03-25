"""Pydantic models for order-related T6 API requests and responses."""

from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Request models  (mirrors the T6 "Create Order" API body)
# ---------------------------------------------------------------------------

class ConsigneeInfo(BaseModel):
    """Consignee / recipient details embedded in an order."""

    consigneename: str = Field(..., description="Consignee full name")
    consigneecorpname: str = Field("", description="Consignee company name")
    countrycode: str = Field(..., description="Destination country ISO-2 code (e.g. 'US')")
    consigneeaddress1: str = Field(..., description="Address line 1")
    consigneeaddress2: str = Field("", description="Address line 2")
    consigneeaddress3: str = Field("", description="Address line 3")
    consigneecity: str = Field(..., description="City")
    consigneeprovince: str = Field("", description="Province / state")
    consigneezipcode: str = Field("", description="Postal / ZIP code")
    consigneetel: str = Field("", description="Telephone number")
    consigneemobile: str = Field("", description="Mobile number")
    consigneehousenumber: str = Field("", description="House number")
    consigneetaxnumber: str = Field("", description="Tax number / VAT ID")
    consigneeemail: str = Field("", description="Email address")
    deliverysitecode: str = Field("", description="Delivery site code")


class VolumeInfo(BaseModel):
    """Package / carton dimensions for one volume unit."""

    customerchildnumber: str = Field("", description="Customer child order number")
    prenum: str = Field("1", description="Number of pieces")
    prewidth: str = Field("0", description="Width in cm")
    prelength: str = Field("0", description="Length in cm")
    preheight: str = Field("0", description="Height in cm")
    prerweight: str = Field("0", description="Weight in kg")


class ItemInfo(BaseModel):
    """Customs declaration item."""

    skucode: str = Field("", description="SKU code")
    cnname: str = Field(..., description="Chinese product name")
    enname: str = Field(..., description="English product name")
    hscode: str = Field("", description="HS code for customs")
    quantity: str = Field("1", description="Quantity")
    quantityunit: str = Field("PCS", description="Unit (PCS, SET, …)")
    price: str = Field("0", description="Declared unit price")
    declarecurrency: str = Field("USD", description="Currency code")
    weight: str = Field("0", description="Item weight in kg")
    origin: str = Field("CN", description="Country of origin")
    model: str = Field("", description="Product model")
    note: str = Field("", description="Remarks")
    material: str = Field("", description="Material URL / description")
    brand: str = Field("", description="Brand name")
    usage: str = Field("", description="Usage / purpose")


class OrderData(BaseModel):
    """The inner ``order`` object for a create-order request."""

    channelid: str = Field(..., description="Shipping channel ID (e.g. 'HK_TNT')")
    customernumber1: str = Field("", description="Customer reference number 1")
    customernumber2: str = Field("", description="Customer reference number 2")
    number: str = Field("1", description="Total number of packages")
    isbattery: str = Field("0", description="Contains battery? 0=no, 1=yes")
    isinsurance: str = Field("0", description="Needs insurance? 0=no, 1=yes")
    forecastweight: str = Field("0", description="Forecast weight in kg")
    packagetypecode: str = Field("O", description="Package type code")
    goodstypecode: str = Field("WPX", description="Goods type code (WPX/DOC)")
    countrycode: str = Field(..., description="Destination country code")
    # Consignee fields are flattened into this object by the API
    consigneename: str = Field(..., description="Consignee name")
    consigneecorpname: str = Field("", description="Company")
    consigneeaddress1: str = Field(..., description="Address line 1")
    consigneeaddress2: str = Field("", description="Address line 2")
    consigneeaddress3: str = Field("", description="Address line 3")
    consigneecity: str = Field(..., description="City")
    consigneeprovince: str = Field("", description="Province / state")
    consigneezipcode: str = Field("", description="Postal code")
    consigneetel: str = Field("", description="Phone")
    consigneemobile: str = Field("", description="Mobile")
    consigneehousenumber: str = Field("", description="House number")
    consigneetaxnumber: str = Field("", description="Tax number")
    consigneeemail: str = Field("", description="Email")
    deliverysitecode: str = Field("", description="Delivery site code")


class OrderRequestItem(BaseModel):
    """A single shipment entry in the ``datas`` array."""

    order: OrderData
    volumes: List[VolumeInfo] = Field(default_factory=list)
    items: List[ItemInfo] = Field(default_factory=list)


class CreateOrderRequest(BaseModel):
    """Top-level body for the Create Order API (``/api/Open/Order``)."""

    datas: List[OrderRequestItem] = Field(..., min_length=1)


class CreateFBAOrderRequest(BaseModel):
    """Top-level body for the Create FBA Order API (``/api/Open/FBAOrder``)."""

    datas: List[OrderRequestItem] = Field(..., min_length=1)


# ---------------------------------------------------------------------------
# Response models
# ---------------------------------------------------------------------------

class ChildOrder(BaseModel):
    """Child order number pair returned after creation."""

    systemnumber: str = ""
    customernumber: str = ""


class OrderResultData(BaseModel):
    """Inner ``data`` object in a create-order response."""

    code: str = "0"
    msg: str = ""
    customernumber: str = ""
    systemnumber: str = ""
    waybillnumber: str = ""
    shortnumber: str = ""
    isRemote: str = ""
    childs: List[ChildOrder] = Field(default_factory=list)


class OrderSummary(BaseModel):
    """Lightweight order summary returned by the pageOrders endpoint."""

    systemnumber: str = ""
    customernumber: str = ""
    waybillnumber: str = ""
    channelid: str = ""
    countrycode: str = ""
    status: str = ""
    forecastweight: str = ""
    createtime: str = ""
