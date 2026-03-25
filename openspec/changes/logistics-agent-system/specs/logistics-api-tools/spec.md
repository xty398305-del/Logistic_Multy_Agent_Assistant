## ADDED Requirements

### Requirement: Tool functions match T6 API specifications
Each tool function SHALL correspond to one T6 API endpoint and MUST accept parameters matching the API's request schema and return data matching the API's response schema.

#### Scenario: Create order tool parameters match API
- **WHEN** the create_order tool is called
- **THEN** it SHALL accept authentication (code, token), order details (channelid, countrycode, consignee info), volumes, and items as defined in the T6 API doc

#### Scenario: Tool returns structured response
- **WHEN** any tool function is called
- **THEN** it SHALL return a dictionary with `code`, `msg`, and `data` fields matching the T6 API response format

### Requirement: Unified authentication handling
All tool functions SHALL handle authentication uniformly by injecting the API code and token from configuration, so sub-agents do not need to manage credentials.

#### Scenario: Auth injection
- **WHEN** a tool function is called by a sub-agent
- **THEN** the tool SHALL automatically inject the configured `code` and `token` into the API request body

### Requirement: Input validation with Pydantic models
All tool functions SHALL validate input parameters using Pydantic models before making API calls.

#### Scenario: Valid input
- **WHEN** a tool receives valid parameters matching the Pydantic schema
- **THEN** the tool SHALL proceed with the API call

#### Scenario: Invalid input
- **WHEN** a tool receives parameters that fail Pydantic validation
- **THEN** the tool SHALL return a descriptive error message listing the invalid fields

### Requirement: Consistent error handling
All tool functions SHALL implement consistent error handling that wraps API errors, network errors, and validation errors into a unified error format.

#### Scenario: API returns error code
- **WHEN** the API response contains a non-zero `code`
- **THEN** the tool SHALL return `{"success": false, "error": "<msg>", "error_code": "<code>"}`

#### Scenario: Network timeout
- **WHEN** the API call times out
- **THEN** the tool SHALL return a timeout error with a user-friendly message

### Requirement: Mock/Real API switching
Each tool function SHALL support switching between mock and real API calls via a configuration flag (`USE_MOCK_API=true/false`).

#### Scenario: Mock mode enabled
- **WHEN** `USE_MOCK_API` is set to `true`
- **THEN** the tool SHALL call the mock client instead of making real HTTP requests

#### Scenario: Real mode enabled
- **WHEN** `USE_MOCK_API` is set to `false`
- **THEN** the tool SHALL make actual HTTP POST requests to the T6 API base URL
