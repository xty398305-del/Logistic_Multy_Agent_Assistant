## ADDED Requirements

### Requirement: Query shipment tracking info
The tracking agent SHALL retrieve full tracking history for a shipment by its order number, system number, or waybill number.

#### Scenario: Successful tracking query
- **WHEN** user requests tracking for a valid order number
- **THEN** the agent SHALL return a chronological list of tracking events with timestamps, locations, and status descriptions

#### Scenario: Order not found
- **WHEN** user requests tracking for a non-existent order number
- **THEN** the agent SHALL inform the user that the order was not found

#### Scenario: No tracking events yet
- **WHEN** user requests tracking for a newly created order with no events
- **THEN** the agent SHALL inform the user that no tracking events are available yet

### Requirement: Get order annexes
The tracking agent SHALL retrieve attachment/annex information associated with an order (e.g., customs documents, invoices).

#### Scenario: Successful annex retrieval
- **WHEN** user requests annexes for an order that has attachments
- **THEN** the agent SHALL return the list of annex files with names and download URLs

#### Scenario: No annexes available
- **WHEN** user requests annexes for an order with no attachments
- **THEN** the agent SHALL inform the user that no annexes are available

### Requirement: Get pickup information
The tracking agent SHALL retrieve pickup/collection information for an order including pickup time and location.

#### Scenario: Successful pickup info retrieval
- **WHEN** user requests pickup info for an order that has been picked up
- **THEN** the agent SHALL return pickup date, time, location, and handler details

### Requirement: Get order volume details
The tracking agent SHALL retrieve the actual measured volume and weight details of an order's packages.

#### Scenario: Successful volume retrieval
- **WHEN** user requests volume details for a processed order
- **THEN** the agent SHALL return actual weight, dimensions (length × width × height), and volumetric weight for each package
