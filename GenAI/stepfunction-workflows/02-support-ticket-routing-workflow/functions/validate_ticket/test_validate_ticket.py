"""Offline tests for validate_ticket.py - no AWS calls."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from validate_ticket import validate_ticket, handler  # noqa: E402


def good(**changes):
    t = {"ticketId": "T-1", "customerId": "C-300", "channel": "email",
         "subject": "Charged twice", "body": "Please refund."}
    t.update(changes)
    return t


def check(ticket, index=0):
    return validate_ticket("B-1", index, ticket)


class Valid(unittest.TestCase):
    def test_good_ticket(self):
        r = check(good())
        self.assertTrue(r["valid"])
        self.assertEqual(r["reasonCodes"], [])
        self.assertEqual(r["sortKey"], "T-1")
        self.assertEqual(r["ticket"]["customerId"], "C-300")

    def test_optional_severity_valid(self):
        self.assertTrue(check(good(reportedSeverity="HIGH"))["valid"])

    def test_severity_null_treated_as_absent(self):
        self.assertTrue(check(good(reportedSeverity=None))["valid"])

    def test_limits_exactly(self):
        self.assertTrue(check(good(subject="s" * 200, body="b" * 5000))["valid"])

    def test_handler(self):
        r = handler({"batchId": "B-1", "index": 2, "ticket": good()}, None)
        self.assertEqual((r["batchId"], r["index"], r["valid"]), ("B-1", 2, True))


class Invalid(unittest.TestCase):
    def assertCodes(self, result, codes):
        self.assertFalse(result["valid"])
        self.assertEqual(result["reasonCodes"], codes + ["INVALID_TICKET"])
        self.assertNotIn("ticket", result)

    def test_not_object(self):
        r = check("text", index=3)
        self.assertCodes(r, ["TICKET_NOT_OBJECT"])
        self.assertEqual(r["details"]["TICKET_NOT_OBJECT"], {"index": 3, "receivedType": "string"})
        self.assertEqual(r["sortKey"], "#3")

    def test_missing_field(self):
        t = good(); del t["customerId"]
        self.assertCodes(check(t), ["MISSING_FIELD:customerId"])

    def test_blank_field(self):
        self.assertCodes(check(good(body="   ")), ["MISSING_FIELD:body"])

    def test_missing_ticket_id_uses_index_sort_key(self):
        t = good(); del t["ticketId"]
        r = check(t, index=5)
        self.assertCodes(r, ["MISSING_FIELD:ticketId"])
        self.assertIsNone(r["ticketId"])
        self.assertEqual(r["sortKey"], "#5")

    def test_ticket_id_not_string(self):
        r = check(good(ticketId=5), index=1)
        self.assertCodes(r, ["INVALID_FIELD_TYPE:ticketId"])
        self.assertEqual(r["details"]["INVALID_FIELD_TYPE:ticketId"], {"receivedType": "number"})
        self.assertEqual(r["sortKey"], "#1")

    def test_invalid_channel(self):
        r = check(good(channel="fax"))
        self.assertCodes(r, ["INVALID_CHANNEL"])
        self.assertEqual(r["details"]["INVALID_CHANNEL"]["value"], "fax")

    def test_subject_too_long(self):
        r = check(good(subject="s" * 201))
        self.assertCodes(r, ["SUBJECT_TOO_LONG"])
        self.assertEqual(r["details"]["SUBJECT_TOO_LONG"], {"length": 201, "limit": 200})

    def test_body_too_long(self):
        self.assertCodes(check(good(body="b" * 5001)), ["BODY_TOO_LONG"])

    def test_invalid_severity(self):
        self.assertCodes(check(good(reportedSeverity="URGENT")), ["INVALID_SEVERITY"])

    def test_all_failures_returned_together(self):
        t = good(channel="fax", body="b" * 5001, reportedSeverity="URGENT"); del t["subject"]
        self.assertCodes(check(t), ["MISSING_FIELD:subject", "INVALID_CHANNEL",
                                    "BODY_TOO_LONG", "INVALID_SEVERITY"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
