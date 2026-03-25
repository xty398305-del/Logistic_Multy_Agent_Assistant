## ADDED Requirements

### Requirement: Query available shipping channels
The reference agent SHALL retrieve the list of available shipping channels with their details (ID, name, supported countries, weight limits).

#### Scenario: Successful channel query
- **WHEN** user asks "有哪些可用的物流渠道" or "list available channels"
- **THEN** the agent SHALL return the list of channels with channel ID, name, and service description

### Requirement: Query destination countries
The reference agent SHALL retrieve the list of supported destination countries for a given channel.

#### Scenario: Successful destination query
- **WHEN** user asks for destinations available for a specific channel
- **THEN** the agent SHALL return country codes and names supported by that channel

#### Scenario: Query all destinations
- **WHEN** user asks for all supported destinations without specifying a channel
- **THEN** the agent SHALL return a comprehensive list of all supported countries

### Requirement: Query currency types
The reference agent SHALL retrieve the list of supported currencies for declaration purposes.

#### Scenario: Successful currency query
- **WHEN** user asks about available currencies
- **THEN** the agent SHALL return the list of currency codes and names (e.g., USD, CNY, EUR)

### Requirement: Query product types
The reference agent SHALL retrieve the list of product/goods type codes (e.g., WPX, DOC).

#### Scenario: Successful product type query
- **WHEN** user asks about available product types
- **THEN** the agent SHALL return the list of product type codes and descriptions

### Requirement: Query declaration types
The reference agent SHALL retrieve the list of customs declaration types.

#### Scenario: Successful declaration type query
- **WHEN** user asks about declaration types
- **THEN** the agent SHALL return the list of declaration type codes and descriptions

### Requirement: Query customs clearance types
The reference agent SHALL retrieve the list of customs clearance methods.

#### Scenario: Successful customs type query
- **WHEN** user asks about customs clearance methods
- **THEN** the agent SHALL return the list of clearance type codes and descriptions

### Requirement: Query insurance options
The reference agent SHALL retrieve available insurance options for shipments.

#### Scenario: Successful insurance query
- **WHEN** user asks about insurance options
- **THEN** the agent SHALL return insurance types, coverage amounts, and premium rates

### Requirement: Query terms of sale
The reference agent SHALL retrieve the list of trade terms / terms of sale (e.g., FOB, CIF, EXW).

#### Scenario: Successful terms query
- **WHEN** user asks about terms of sale
- **THEN** the agent SHALL return the list of trade term codes and descriptions

### Requirement: Query export reasons
The reference agent SHALL retrieve the list of export reason codes.

#### Scenario: Successful export reason query
- **WHEN** user asks about export reasons
- **THEN** the agent SHALL return the list of export reason codes and descriptions
