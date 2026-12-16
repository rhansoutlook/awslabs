"""Offline tests for validate_batch.py - no AWS calls."""
import json
import pathlib
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from validate_batch import MalformedBatch, validate_batch, handler, MAX_TICKETS  # noqa: E402

SAMPLE = HERE.parent.parent / "tests" / "inputs" / "batch-valid.json"


def ticket(tid, body="Body text"):
    return {"ticketId": tid, "customerId": "C-300", "channel": "email",
            "subject": "Subject", "body": body}


class ValidBatch(unittest.TestCase):
    def test_sample_batch_passes_unchanged(self):
        batch = json.loads(SAMPLE.read_text())
        result = validate_batch(batch)
        self.assertEqual(result["batchId"], "B-s01-1")
        self.assertEqual(result["ticketCount"], 8)
        self.assertEqual(result["tickets"], batch["tickets"])
        self.assertEqual(result["duplicatesRemoved"], [])

    def test_handler_returns_same_as_validate_batch(self):
        batch = {"batchId": "B-1", "tickets": [ticket("T-1")]}
        self.assertEqual(handler(batch, None), validate_batch(batch))

    def test_exactly_max_tickets_passes(self):
        batch = {"batchId": "B-1", "tickets": [ticket(f"T-{i}") for i in range(MAX_TICKETS)]}
        self.assertEqual(validate_batch(batch)["ticketCount"], MAX_TICKETS)

    def test_exact_duplicate_is_removed(self):
        batch = {"batchId": "B-1", "tickets": [ticket("T-1"), ticket("T-2"), ticket("T-1"), ticket("T-1")]}
        result = validate_batch(batch)
        self.assertEqual([t["ticketId"] for t in result["tickets"]], ["T-1", "T-2"])
        self.assertEqual(result["ticketCount"], 2)
        self.assertEqual(result["duplicatesRemoved"], ["T-1"])

    def test_ticket_without_usable_id_is_kept_for_ticket_level_check(self):
        batch = {"batchId": "B-1", "tickets": [ticket("T-1"), {"customerId": "C-1"}, "not an object"]}
        result = validate_batch(batch)
        self.assertEqual(result["ticketCount"], 3)


class MalformedBatches(unittest.TestCase):
    def assertRejected(self, batch, code):
        with self.assertRaises(MalformedBatch) as ctx:
            validate_batch(batch)
        payload = ctx.exception.payload
        self.assertEqual(payload["reasonCode"], code)
        self.assertEqual(payload["genericCode"], "MALFORMED_INPUT")
        self.assertEqual(json.loads(str(ctx.exception)), payload)   # message is the JSON payload
        return payload["detail"]

    def test_input_not_object(self):
        detail = self.assertRejected("just a string", "INPUT_NOT_OBJECT")
        self.assertEqual(detail, {"receivedType": "string"})

    def test_input_is_a_list(self):
        detail = self.assertRejected([ticket("T-1")], "INPUT_NOT_OBJECT")
        self.assertEqual(detail, {"receivedType": "array"})

    def test_batch_id_absent(self):
        detail = self.assertRejected({"tickets": [ticket("T-1")]}, "BATCH_ID_MISSING")
        self.assertEqual(detail, {"keysReceived": ["tickets"]})

    def test_batch_id_blank(self):
        self.assertRejected({"batchId": "   ", "tickets": [ticket("T-1")]}, "BATCH_ID_MISSING")

    def test_batch_id_not_string(self):
        self.assertRejected({"batchId": 42, "tickets": [ticket("T-1")]}, "BATCH_ID_MISSING")

    def test_tickets_missing(self):
        detail = self.assertRejected({"batchId": "B-1"}, "TICKETS_MISSING")
        self.assertEqual(detail, {"keysReceived": ["batchId"]})

    def test_tickets_not_list(self):
        detail = self.assertRejected({"batchId": "B-1", "tickets": {"T-1": "x"}}, "TICKETS_NOT_LIST")
        self.assertEqual(detail, {"receivedType": "object"})

    def test_tickets_empty(self):
        self.assertRejected({"batchId": "B-1", "tickets": []}, "TICKETS_EMPTY")

    def test_tickets_over_limit(self):
        batch = {"batchId": "B-1", "tickets": [ticket(f"T-{i}") for i in range(MAX_TICKETS + 1)]}
        detail = self.assertRejected(batch, "TICKETS_OVER_LIMIT")
        self.assertEqual(detail, {"count": MAX_TICKETS + 1, "limit": MAX_TICKETS})

    def test_duplicate_id_with_different_content(self):
        batch = {"batchId": "B-1", "tickets": [ticket("T-1", "A"), ticket("T-2"), ticket("T-1", "B")]}
        detail = self.assertRejected(batch, "DUPLICATE_TICKET_ID_CONFLICT")
        self.assertEqual(detail, {"ticketIds": ["T-1"]})

    def test_first_failure_wins(self):
        # batchId missing AND tickets missing: only the first check's code is reported
        self.assertRejected({}, "BATCH_ID_MISSING")


if __name__ == "__main__":
    unittest.main(verbosity=2)
