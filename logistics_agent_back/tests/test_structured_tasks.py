"""Tests for structured tasks and deterministic order execution."""

from __future__ import annotations

import unittest

from logistics_agent.tasking.executor import DeterministicTaskExecutor
from logistics_agent.tools.order_tools import (
    cancel_order_task,
    confirm_order_task,
    prepare_create_order,
    prepare_delete_waybill,
    query_orders,
)


class DeterministicTaskExecutorTests(unittest.TestCase):
    def test_read_task_executes_immediately(self):
        executor = DeterministicTaskExecutor()
        calls = []
        executor.register(
            domain="test",
            action="read",
            validator=lambda p: {"value": int(p["value"])},
            handler=lambda p: calls.append(p["value"]) or {
                "success": True, "message": "ok", "data": p["value"]
            },
        )
        result = executor.submit(domain="test", action="read", parameters={"value": "3"})
        self.assertEqual(result["status"], "succeeded")
        self.assertEqual(calls, [3])

    def test_write_task_waits_for_confirmation_and_runs_once(self):
        executor = DeterministicTaskExecutor()
        calls = []
        executor.register(
            domain="test",
            action="write",
            validator=lambda p: {"value": int(p["value"])},
            handler=lambda p: calls.append(p["value"]) or {
                "success": True, "message": "written", "data": p["value"]
            },
            requires_confirmation=True,
            summarizer=lambda p: f"Write {p['value']}",
        )
        prepared = executor.submit(domain="test", action="write", parameters={"value": "7"})
        self.assertEqual(prepared["status"], "pending_confirmation")
        self.assertEqual(calls, [])

        first = executor.confirm(prepared["task_id"])
        second = executor.confirm(prepared["task_id"])
        self.assertEqual(first["status"], "succeeded")
        self.assertEqual(second, first)
        self.assertEqual(calls, [7])

    def test_cancelled_task_never_executes(self):
        executor = DeterministicTaskExecutor()
        calls = []
        executor.register(
            domain="test",
            action="delete",
            validator=lambda p: dict(p),
            handler=lambda p: calls.append(p) or {"success": True},
            requires_confirmation=True,
        )
        prepared = executor.submit(domain="test", action="delete", parameters={"id": "1"})
        cancelled = executor.cancel(prepared["task_id"])
        confirm_after_cancel = executor.confirm(prepared["task_id"])

        self.assertEqual(cancelled["status"], "cancelled")
        self.assertEqual(confirm_after_cancel, cancelled)
        self.assertEqual(calls, [])

    def test_unregistered_action_is_rejected(self):
        executor = DeterministicTaskExecutor()
        result = executor.submit(domain="order", action="drop_all", parameters={})
        self.assertEqual(result["error_code"], "TASK_NOT_ALLOWED")


class OrderTaskGatewayTests(unittest.TestCase):
    def test_create_requires_confirmation(self):
        before = query_orders()["data"]["total"]
        result = prepare_create_order(
            channel_id="SZ_DHL",
            country_code="US",
            consignee_name="Alice",
            consignee_address="1 Main St",
            consignee_city="Los Angeles",
            customer_number="TEST-CONFIRM-001",
        )
        after_prepare = query_orders()["data"]["total"]
        self.assertEqual(result["status"], "pending_confirmation")
        self.assertTrue(result["confirmation_required"])
        self.assertEqual(before, after_prepare)

        confirmed = confirm_order_task(result["task_id"])
        self.assertEqual(confirmed["status"], "succeeded")

    def test_delete_can_be_cancelled(self):
        result = prepare_delete_waybill("T620200715-2002")
        cancelled = cancel_order_task(result["task_id"])
        self.assertEqual(cancelled["status"], "cancelled")

    def test_invalid_query_is_rejected_before_backend(self):
        result = query_orders(page=0, page_size=20)
        self.assertEqual(result["error_code"], "TASK_VALIDATION_ERROR")


if __name__ == "__main__":
    unittest.main()
