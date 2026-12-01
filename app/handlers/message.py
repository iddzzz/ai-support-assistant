from email.utils import parseaddr
import logging

from app.clients.db import AssistantDB
from app.clients.gmail import HANDLED_LABEL, Gmail, get_headers, get_body
from app.config import settings

logger = logging.getLogger(__name__)


def handle_message(gmail: Gmail, message_id: str) -> None:
    db = AssistantDB()

    message = gmail.get_message(message_id)
    headers = get_headers(message)

    logger.info("New email from %s: %s", headers.get("from"), headers.get("subject"))

    if not (
        (settings.mode == "dev" and settings.dev_email_listened_to in headers.get("from")) 
        or (settings.mode == "production")
        ):
        return

    event = db.start_event(message_id)
    if event is None:
        gmail.add_label(message_id, HANDLED_LABEL)
        return
    try:
        sender = parseaddr(headers.get("from", ""))[1]
        ticket_id = db.upsert_ticket(message["threadId"], sender, headers.get("subject", ""))
        db.save_message(ticket_id, message_id, "in", sender, get_body(message))
        gmail.add_label(message_id, HANDLED_LABEL)
        db.finish_event(event["id"], "processed", {"action": "saved"})
    except Exception as err:
        AssistantDB().fail_event(event["id"], str(err))
        if event["attempts"] >= settings.message_handling_max_attempts:
            gmail.add_label(message_id, HANDLED_LABEL)
        raise
    