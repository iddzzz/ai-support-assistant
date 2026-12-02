from email.utils import parseaddr
import logging

from app.clients.db import AssistantDB
from app.clients.file import get_acknowledgement
from app.clients.gmail import HANDLED_LABEL, Gmail, get_headers, get_body
from app.config import settings
from app.guards.email import email_skip_reason, skip_on_dev

logger = logging.getLogger(__name__)


def handle_message(gmail: Gmail, message_id: str) -> None:
    db = AssistantDB()

    message = gmail.get_message(message_id)
    headers = get_headers(message)

    if skip_on_dev(headers):
        return

    event = db.start_event(message_id)
    if event is None:
        gmail.add_label(message_id, HANDLED_LABEL)
        return
    try:
        reason = email_skip_reason(message, headers, gmail.address)
        if reason:
            db.finish_event(event["id"], "skipped", {"reason": "reason"})

        logger.info("New email from %s: %s", headers.get("from"), headers.get("subject"))

        sender = parseaddr(headers.get("from", ""))[1]
        ticket_id = db.upsert_ticket(message["threadId"], sender, headers.get("subject", ""))
        db.save_message(ticket_id, message_id, "in", sender, get_body(message))

        reply_message = get_acknowledgement()
        sent = gmail.send_reply(message, reply_message)
        db.save_message(ticket_id, sent["id"], "out", gmail.address, reply_message)
        db.update_ticket(ticket_id, "answered")

        gmail.add_label(message_id, HANDLED_LABEL)
        db.finish_event(event["id"], "processed", {"action": "acknowledged"})
    except Exception as err:
        AssistantDB().fail_event(event["id"], str(err))
        if event["attempts"] >= settings.message_handling_max_attempts:
            gmail.add_label(message_id, HANDLED_LABEL)
        raise
    