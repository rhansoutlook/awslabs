"""TktValidateBatch - batch-level validation for the support-ticket routing workflow.

Raises MalformedBatch on the first failed check (each check depends on the one before).
Returns the batch with exact duplicate tickets removed when every check passes.
"""
import json

MAX_TICKETS = 50
GENERIC_CODE = "MALFORMED_INPUT"


class MalformedBatch(Exception):
    """A batch that cannot be processed. The class name is the error name
    that Step Functions matches in the Catch on the ValidateBatch state."""

    def __init__(self, reason_code, detail=None):
        self.payload = {
            "reasonCode": reason_code,
            "genericCode": GENERIC_CODE,
            "detail": detail or {},
        }
        super().__init__(json.dumps(self.payload))


def json_type(value):
    """Name a Python value by its JSON type, for readable error detail."""
    if value is None:
        return "null"
    if isinstance(value, bool):          # must come before int: bool is a subclass of int
        return "boolean"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    return type(value).__name__


def validate_batch(batch):
    # 1. The input must be a JSON object
    if not isinstance(batch, dict):
        raise MalformedBatch("INPUT_NOT_OBJECT", {"receivedType": json_type(batch)})
    keys = sorted(batch.keys())

    # 2. batchId must be a non-empty string
    batch_id = batch.get("batchId")
    if not isinstance(batch_id, str) or not batch_id.strip():
        raise MalformedBatch("BATCH_ID_MISSING", {"keysReceived": keys})

    # 3. tickets must be present
    if "tickets" not in batch:
        raise MalformedBatch("TICKETS_MISSING", {"keysReceived": keys})
    tickets = batch["tickets"]

    # 4. tickets must be a list
    if not isinstance(tickets, list):
        raise MalformedBatch("TICKETS_NOT_LIST", {"receivedType": json_type(tickets)})

    # 5. tickets must not be empty
    if not tickets:
        raise MalformedBatch("TICKETS_EMPTY")

    # 6. at most MAX_TICKETS tickets
    if len(tickets) > MAX_TICKETS:
        raise MalformedBatch("TICKETS_OVER_LIMIT", {"count": len(tickets), "limit": MAX_TICKETS})

    # 7. duplicate ticketIds: exact copies are removed, different content is a conflict
    kept, first_seen, removed, conflicts = [], {}, [], set()
    for ticket in tickets:
        ticket_id = ticket.get("ticketId") if isinstance(ticket, dict) else None
        if not isinstance(ticket_id, str) or not ticket_id.strip():
            kept.append(ticket)          # no usable ID: ValidateTicket reports it per ticket
            continue
        if ticket_id not in first_seen:
            first_seen[ticket_id] = ticket
            kept.append(ticket)
        elif ticket == first_seen[ticket_id]:
            if ticket_id not in removed:
                removed.append(ticket_id)
        else:
            conflicts.add(ticket_id)
    if conflicts:
        raise MalformedBatch("DUPLICATE_TICKET_ID_CONFLICT", {"ticketIds": sorted(conflicts)})

    return {
        "batchId": batch_id,
        "ticketCount": len(kept),
        "tickets": kept,
        "duplicatesRemoved": removed,
    }


def handler(event, context):
    """Lambda entry point. The state machine passes the whole batch as the event."""
    return validate_batch(event)
