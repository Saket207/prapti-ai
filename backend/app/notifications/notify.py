"""
The four emails of Prapti.

match_found     the owner: a strong match is here
claim_received  the finder: the owner gave the right answer
handover_ready  the owner: your handover code is ready
returned        both: the item is back
"""

from html import escape
import logging
from typing import Any, Dict, NamedTuple, Optional

from app.config import settings
from app.ml.matching import get_location_metadata
from app.notifications.email_sender import send_email

logger = logging.getLogger("prapti-notify")


class Message(NamedTuple):
    subject: str
    heading: str
    text: str
    button: str
    path: str


MESSAGES = {
    "match_found": Message(
        "We may have found your {item}", "We may have found your {item}.",
        "A found item looks like the one you lost. Open Prapti, look at the photo and answer the finder's question.",
        "See the match", "/items"),
    "claim_received": Message(
        "The owner of the {item} is here", "Good news. The owner answered your question.",
        "Please meet the owner at a safe place on campus. Ask for the handover code, and type it in Prapti.",
        "Confirm the handover", "/handover"),
    "handover_ready": Message(
        "Your handover code for the {item} is ready", "You gave the right answer.",
        "Your handover code is in Prapti. Show it to the finder only when you have the item in your hand.",
        "Show my code", "/items"),
    "returned": Message(
        "The {item} is back with its owner", "It is back home.",
        "The handover is complete and this report is closed. Thank you for using Prapti.",
        "Open Prapti", "/items"),
}


def _html(message: Message, name: str, item: str, place: str, link: str) -> str:
    heading, text = (escape(s.format(item=item)) for s in (message.heading, message.text))
    place_row = f'<p style="margin:18px 0 0;font-size:14px;color:#6b5d4d">Place: <b>{escape(place)}</b></p>' if place else ""
    return f"""<!doctype html><html lang="en"><body style="margin:0;background:#f4ead7;font-family:Georgia,serif;color:#2a1d16">
<table width="100%" cellpadding="0" cellspacing="0" style="padding:32px 12px"><tr><td align="center">
<table width="100%" cellpadding="0" cellspacing="0" style="max-width:520px;background:#fffaf0;border:2px solid #2a1d16;border-radius:14px">
<tr><td style="padding:20px 28px;background:#c8472b;color:#fffaf0;font-size:22px;font-weight:bold;border-radius:11px 11px 0 0">Prapti</td></tr>
<tr><td style="padding:28px"><p style="margin:0 0 12px;font-size:16px">Hello {escape(name)},</p>
<h1 style="margin:0 0 12px;font-size:26px;line-height:1.2">{heading}</h1>
<p style="margin:0;font-size:16px;line-height:1.55">{text}</p>{place_row}
<p style="margin:26px 0 0"><a href="{escape(link)}" style="display:inline-block;background:#2a1d16;color:#fffaf0;padding:13px 22px;border-radius:999px;text-decoration:none;font-size:16px">{message.button}</a></p>
</td></tr></table>
<p style="font-size:12px;color:#6b5d4d;max-width:480px">Prapti is a student project for Dayananda Sagar College of Engineering. You get this email because you reported an item.</p>
</td></tr></table></body></html>"""


def notify(event: str, recipient: Dict[str, Any], data: Dict[str, Any]) -> bool:
    message = MESSAGES.get(event)
    email = recipient.get("email")
    if not message or not email:
        logger.warning("No email sent for '%s'", event)
        return False
    item = str(data.get("category") or "item").replace("_", " ")
    place = get_location_metadata().get(data.get("location_id"), {}).get("name", "")
    name = recipient.get("full_name") or "there"
    link = settings.FRONTEND_URL.rstrip("/") + message.path
    plain = f"Hello {name},\n\n{message.heading}\n\n{message.text}\n\n{link}\n".replace("{item}", item)
    return send_email(email, message.subject.format(item=item), _html(message, name, item, place, link), plain, name)


def notify_user_by_id(event: str, user_id: Optional[str], data: Dict[str, Any], client: Any) -> bool:
    """Find the person and send the email. An email problem must never break the request."""
    try:
        found = client.table("profiles").select("email, full_name").eq("id", str(user_id)).maybe_single().execute()
        return notify(event, found.data, data) if found and found.data else False
    except Exception:
        logger.exception("Could not send '%s'", event)
        return False
