# Structured Task and Deterministic Execution Layer

## Goal

The LLM understands natural language and selects a domain tool. It does not own
business authorization or execution policy. The task gateway converts tool
arguments into a validated `StructuredTask`, checks a server-owned whitelist,
and deterministically decides whether the task can run immediately.

## Runtime flow

```text
User message
  -> Root Agent routes to Order Agent
  -> Order Agent calls a task-aware tool
  -> Pydantic validator creates canonical parameters
  -> DeterministicTaskExecutor checks (domain, action) whitelist
      -> read action: execute immediately
      -> write action: store pending task and return task_id + preview
  -> user explicitly confirms
  -> confirm_order_task(task_id)
  -> execute the registered handler exactly once
  -> return a stable TaskResult
```

## Safety invariants

1. The model cannot choose an arbitrary handler. Only registered `(domain,
   action)` pairs can execute.
2. Create and delete operations never run during preparation.
3. A pending write has a 15-minute expiry.
4. Confirmation executes a task at most once; repeated confirmation returns the
   stored result.
5. Cancellation removes the pending task without calling the handler.
6. Pydantic validation runs before the Mock/Java client.

## Main files

- `logistics_agent/tasking/models.py`: stable task and result contracts.
- `logistics_agent/tasking/executor.py`: whitelist, validation, confirmation,
  cancellation, expiry, and one-time execution.
- `logistics_agent/tools/order_tools.py`: maps Agent-friendly arguments into
  validated T6 payloads and registered handlers.
- `logistics_agent/sub_agents/order_agent.py`: binds prepare, confirm, cancel,
  and read tools to the Order Agent.

## Java backend migration

Replace the handler implementation only:

```text
current handler -> mock_client.create_order(payload)
future handler  -> java_client.create_order(payload)
```

The Agent tool signatures, structured task model, confirmation flow, and tests
remain unchanged. Authentication, authorization, database transactions, and
idempotency must still be enforced by the Java backend.

## Evaluation hooks

Every task result exposes `task_id`, `domain`, `action`, `status`, `success`,
and `error_code`. These fields can later be logged with ADK events to compare:

- routing accuracy;
- action/tool selection accuracy;
- parameter validation success;
- end-to-end task success;
- confirmation and cancellation rates;
- latency and model-call cost for single-agent versus multi-agent variants.
