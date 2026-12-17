"""TktValidateTicket - per-ticket validation inside the ProcessTickets Map.

Never raises for bad data: returns valid=false with every reason code found,
so a Choice state can route the ticket and the other tickets carry on.
"""
GENERIC_CODE = "INVALID_TICKET"
REQUIRED = ["ticketId", "customerId", "channel", "subject", "body"]
CHANNELS = ["email", "chat", "phone", "web"]
SEVERITIES = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
SUBJECT_LIMIT = 200
BODY_LIMIT = 5000


def json_type(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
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


def validate_ticket(batch_id, index, ticket):
    codes, details = [], {}

    if not isinstance(ticket, dict):
        codes.append("TICKET_NOT_OBJECT")
        details["TICKET_NOT_OBJECT"] = {"index": index, "receivedType": json_type(ticket)}
    else:
        # Required fields: absent/null/blank -> MISSING_FIELD, wrong type -> INVALID_FIELD_TYPE
        for field in REQUIRED:
            value = ticket.get(field)
            if value is None or (isinstance(value, str) and not value.strip()):
                codes.append(f"MISSING_FIELD:{field}")
            elif not isinstance(value, str):
                code = f"INVALID_FIELD_TYPE:{field}"
                codes.append(code)
                details[code] = {"receivedType": json_type(value)}

        channel = ticket.get("channel")
        if isinstance(channel, str) and channel.strip() and channel not in CHANNELS:
            codes.append("INVALID_CHANNEL")
            details["INVALID_CHANNEL"] = {"value": channel, "allowed": CHANNELS}

        subject = ticket.get("subject")
        if isinstance(subject, str) and len(subject) > SUBJECT_LIMIT:
            codes.append("SUBJECT_TOO_LONG")
            details["SUBJECT_TOO_LONG"] = {"length": len(subject), "limit": SUBJECT_LIMIT}

        body = ticket.get("body")
        if isinstance(body, str) and len(body) > BODY_LIMIT:
            codes.append("BODY_TOO_LONG")
            details["BODY_TOO_LONG"] = {"length": len(body), "limit": BODY_LIMIT}

        if ticket.get("reportedSeverity") is not None and ticket["reportedSeverity"] not in SEVERITIES:
            codes.append("INVALID_SEVERITY")
            details["INVALID_SEVERITY"] = {"value": ticket["reportedSeverity"], "allowed": SEVERITIES}

    if codes:
        codes.append(GENERIC_CODE)

    ticket_id = ticket.get("ticketId") if isinstance(ticket, dict) else None
    usable_id = isinstance(ticket_id, str) and bool(ticket_id.strip())

    result = {
        "batchId": batch_id,
        "index": index,
        "ticketId": ticket_id if usable_id else None,
        "sortKey": ticket_id if usable_id else f"#{index}",   # TktRouting sort key
        "valid": not codes,
        "reasonCodes": codes,
        "details": details,
    }
    if not codes:
        result["ticket"] = ticket          # later stages need customerId, body, reportedSeverity
    return result


def handler(event, context):
    """Lambda entry point. Event = one Map iteration's input: {batchId, index, ticket}."""
    return validate_ticket(event.get("batchId"), event.get("index"), event.get("ticket"))
