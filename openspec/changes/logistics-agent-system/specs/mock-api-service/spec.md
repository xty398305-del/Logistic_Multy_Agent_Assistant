## ADDED Requirements

### Requirement: Mock responses match T6 API response format
All mock responses SHALL exactly match the JSON structure documented in the T6 API specification, including `code`, `msg`, and `data` fields.

#### Scenario: Mock create order response
- **WHEN** the mock client receives a create order request
- **THEN** it SHALL return a response with `code: "0"`, `msg: "success"`, and `data` containing `systemnumber`, `waybillnumber`, `customernumber`, and `childs` array

#### Scenario: Mock error response
- **WHEN** the mock client is configured to simulate an error scenario
- **THEN** it SHALL return a response with non-zero `code` and descriptive `msg`

### Requirement: Mock data covers realistic logistics scenarios
The mock data SHALL include realistic sample data covering common logistics scenarios including domestic and international shipments to multiple countries.

#### Scenario: Multiple destination countries
- **WHEN** mock data is loaded
- **THEN** it SHALL include orders to at least 5 different countries (US, RU, JP, DE, AU)

#### Scenario: Multiple shipping channels
- **WHEN** mock data is loaded
- **THEN** it SHALL include at least 3 different shipping channels with distinct pricing

### Requirement: Mock tracking data includes realistic timeline
The mock tracking data SHALL include multi-step tracking events that simulate realistic shipment progression.

#### Scenario: Full tracking timeline
- **WHEN** tracking is queried for a completed shipment
- **THEN** the mock SHALL return events including: order created, picked up, departed origin, in transit, arrived at destination, customs cleared, out for delivery, delivered

#### Scenario: In-transit order tracking
- **WHEN** tracking is queried for an in-transit shipment
- **THEN** the mock SHALL return partial tracking events up to the current simulated status

### Requirement: Mock client supports deterministic responses
The mock client SHALL provide deterministic responses based on input parameters, so the same input always produces the same output.

#### Scenario: Same order number returns same tracking
- **WHEN** the mock client is called twice with the same order number for tracking
- **THEN** it SHALL return identical tracking results both times

#### Scenario: Different order numbers return different data
- **WHEN** the mock client is called with different order numbers
- **THEN** it SHALL return different but valid mock data for each
