## ADDED Requirements

### Requirement: Chat page provides conversational AI interface
The ChatPage SHALL provide a chat-style interface where users can send natural language messages to the logistics AI agent and receive responses in real-time.

#### Scenario: User sends a message
- **WHEN** user types a message and clicks send (or presses Enter)
- **THEN** the message SHALL appear in the chat history and the system SHALL display a loading indicator while waiting for the agent response

#### Scenario: Agent response displayed
- **WHEN** the agent returns a response
- **THEN** the response SHALL be rendered in the chat history with clear visual distinction from user messages (e.g., different alignment, avatar, or background color)

#### Scenario: Error during agent call
- **WHEN** the backend returns an error
- **THEN** the chat interface SHALL display a user-friendly error message without crashing

### Requirement: Chat page preserves conversation history
The ChatPage SHALL maintain the full conversation history within the current session.

#### Scenario: Scrollable history
- **WHEN** the conversation exceeds the visible area
- **THEN** the chat area SHALL be scrollable and auto-scroll to the latest message

#### Scenario: Session persistence
- **WHEN** the user navigates away from the chat page and returns
- **THEN** the conversation history within the same browser session SHALL be preserved

### Requirement: Dashboard page displays order overview
The DashboardPage SHALL display a summary view of recent shipment orders with key metrics.

#### Scenario: Order list display
- **WHEN** user navigates to the dashboard page
- **THEN** the page SHALL display a list/table of recent orders with columns: order number, destination, status, channel, weight, and creation date

#### Scenario: Status indicators
- **WHEN** orders are displayed
- **THEN** each order SHALL show a color-coded status badge (e.g., green for delivered, yellow for in transit, gray for pending)

### Requirement: Dashboard page shows summary metrics
The DashboardPage SHALL display summary metric cards at the top of the page.

#### Scenario: Metrics display
- **WHEN** the dashboard loads
- **THEN** it SHALL show metric cards for: total orders, orders in transit, orders delivered, and pending orders

### Requirement: Navigation between pages
The Web UI SHALL provide navigation to switch between the Chat page and Dashboard page.

#### Scenario: Navigation via sidebar or header
- **WHEN** user clicks a navigation link
- **THEN** the app SHALL navigate to the selected page without full page reload (SPA routing)

### Requirement: FastAPI backend serves chat and data endpoints
The FastAPI server SHALL expose REST API endpoints for the frontend to communicate with the ADK agent system.

#### Scenario: Chat endpoint
- **WHEN** frontend sends POST to `/api/chat` with `{"message": "...", "session_id": "..."}`
- **THEN** the server SHALL invoke the ADK agent runner and return `{"response": "...", "session_id": "..."}`

#### Scenario: Orders endpoint
- **WHEN** frontend sends GET to `/api/orders`
- **THEN** the server SHALL return a list of mock orders for the dashboard display

### Requirement: Responsive and modern UI design
The Web UI SHALL use Tailwind CSS for styling and provide a clean, modern, and responsive design.

#### Scenario: Mobile viewport
- **WHEN** the page is viewed on a small screen (< 768px)
- **THEN** the layout SHALL adapt to a single-column view with readable text and tappable buttons

#### Scenario: Desktop viewport
- **WHEN** the page is viewed on a desktop screen (>= 1024px)
- **THEN** the layout SHALL use a sidebar navigation with a spacious content area
