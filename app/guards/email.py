from email.utils import parseaddr
import logging

from app.config import settings


logger = logging.getLogger(__name__)


def skip_on_dev(headers) -> bool:
    """On development mode, check if sender in the allowed list"""
    sender = parseaddr(headers.get("from", ""))[1]
    if (settings.mode == "dev" and settings.dev_email_listened_to != sender):
        logger.debug("Skip email from %s on dev", sender)
        return True
    return False


def email_skip_reason(message: dict, headers: dict[str, str], own_address: str) -> str | None:
    """Return why the bot must not answer this message, or None when it may."""
    if "SENT" in message.get("labelIds", []):
        return "sent by us"
    if parseaddr(headers.get("from", ""))[1].lower() == own_address.lower():
        return "from our own address"
    auto_submitted = headers.get("auto-submitted", "no").strip().lower()
    if auto_submitted != "no":
        return f"auto-submitted: {auto_submitted}"
    if headers.get("precedence", "").strip().lower() in {"bulk", "list", "junk"}:
        return "bulk or list mail"
    return None