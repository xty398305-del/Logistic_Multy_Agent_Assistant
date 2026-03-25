## ADDED Requirements

### Requirement: Create standard shipment order
The order agent SHALL create a standard shipment order by calling the Create Order API with all required fields including channel, destination country, consignee info, package volumes, and item declarations.

#### Scenario: Successful order creation
- **WHEN** user provides channel ID, destination country, consignee details, and item information
- **THEN** the agent SHALL call the create order tool and return the system number, waybill number, and customer number

#### Scenario: Missing required fields
- **WHEN** user does not provide required fields (e.g., channel ID or country code)
- **THEN** the agent SHALL ask the user to provide the missing information before calling the API

#### Scenario: Order creation failure
- **WHEN** the API returns a non-zero error code
- **THEN** the agent SHALL report the error message and suggest how to fix it

### Requirement: Create FBA shipment order
The order agent SHALL create FBA (Fulfillment by Amazon) orders with FBA-specific fields including Amazon reference ID and FBA warehouse code.

#### Scenario: Successful FBA order creation
- **WHEN** user provides FBA-specific fields (Amazon reference, warehouse code) along with standard order fields
- **THEN** the agent SHALL call the create FBA order tool and return the system number and waybill number

### Requirement: Delete waybill
The order agent SHALL delete an existing waybill by its system number or customer reference number.

#### Scenario: Successful deletion
- **WHEN** user requests deletion of a waybill with a valid order number
- **THEN** the agent SHALL call the delete tool and confirm successful deletion

#### Scenario: Deletion of non-existent order
- **WHEN** user requests deletion of an order that does not exist
- **THEN** the agent SHALL return an appropriate error message

### Requirement: Get waybill number
The order agent SHALL retrieve the waybill number for an order that was created without one.

#### Scenario: Successful waybill number retrieval
- **WHEN** user requests waybill number for a valid system order number
- **THEN** the agent SHALL return the waybill number and short number

### Requirement: Query orders with pagination
The order agent SHALL support paginated querying of orders with filters such as date range, status, and customer number.

#### Scenario: Query orders by date range
- **WHEN** user requests to list orders within a specific date range
- **THEN** the agent SHALL return a paginated list of orders with key details (order number, status, destination, weight)

#### Scenario: Empty result set
- **WHEN** no orders match the query criteria
- **THEN** the agent SHALL inform the user that no matching orders were found

### Requirement: Get shipping label
The order agent SHALL retrieve the shipping label (PDF URL or base64) for a given order.

#### Scenario: Successful label retrieval
- **WHEN** user requests a label for a valid order number
- **THEN** the agent SHALL return the label URL or indicate the label format

### Requirement: Get express info
The order agent SHALL retrieve the last-mile express carrier and tracking number for an order.

#### Scenario: Successful express info retrieval
- **WHEN** user requests express info for a shipped order
- **THEN** the agent SHALL return the express carrier name and tracking number
