## ADDED Requirements

### Requirement: Search channel pricing
The pricing agent SHALL search for available shipping channel prices based on destination country, weight, and package dimensions.

#### Scenario: Successful price search
- **WHEN** user provides destination country and package weight
- **THEN** the agent SHALL return a list of available channels with their prices, transit times, and service types

#### Scenario: No channels available
- **WHEN** no channels serve the requested destination
- **THEN** the agent SHALL inform the user that no channels are available for the given destination

### Requirement: Calculate shipping price
The pricing agent SHALL calculate the exact shipping price for a specific channel and package specification.

#### Scenario: Successful price calculation
- **WHEN** user provides channel ID, destination, weight, and dimensions
- **THEN** the agent SHALL return the calculated freight cost, fuel surcharge, and total price with currency

#### Scenario: Weight exceeds channel limit
- **WHEN** the package weight exceeds the channel's maximum weight limit
- **THEN** the agent SHALL inform the user about the weight limit and suggest alternative channels

### Requirement: Query order fee details
The pricing agent SHALL retrieve the detailed fee breakdown for an existing order (orderRecSheets).

#### Scenario: Successful fee query
- **WHEN** user requests fee details for a valid order
- **THEN** the agent SHALL return itemized fees including base freight, surcharges, insurance, and total amount

### Requirement: Query order pre-deduction amount
The pricing agent SHALL retrieve the pre-deducted (withheld) amount for an order (orderAmt).

#### Scenario: Successful amount query
- **WHEN** user requests pre-deduction amount for a valid order
- **THEN** the agent SHALL return the pre-deducted amount with currency information
