import logging

from app.clients.gmail import HANDLED_LABEL, Gmail, get_headers
from app.config import settings

logger = logging.getLogger(__name__)


def handle_message(gmail: Gmail, message_id: str) -> None:
    message = gmail.get_message(message_id)
    headers = get_headers(message)

    logger.info("New email from %s: %s", headers.get("from"), headers.get("subject"))

    if settings.mode == "dev" and settings.dev_email_listened_to in headers.get("from"):
        gmail.add_label(message_id, HANDLED_LABEL)
    elif settings.mode == "production":
        gmail.add_label(message_id, HANDLED_LABEL)
    