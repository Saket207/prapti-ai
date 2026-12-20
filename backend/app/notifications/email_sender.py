"""Sends one email with Brevo. Without a key, or in demo mode, it only writes a line in the log."""

from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import logging
import smtplib
from typing import Optional

import requests

from app.config import settings

logger = logging.getLogger("prapti-email")
SENDER_NAME = "Prapti, campus lost and found"


def _with_api(to: str, subject: str, html: str, text: str, name: str) -> bool:
    answer = requests.post(
        "https://api.brevo.com/v3/smtp/email",
        headers={"api-key": settings.BREVO_API_KEY or ""},
        json={"sender": {"name": SENDER_NAME, "email": settings.SENDER_EMAIL}, "to": [{"email": to, "name": name}],
              "subject": subject, "htmlContent": html, "textContent": text},
        timeout=8,
    )
    if not answer.ok:
        logger.warning("Brevo API answered %s", answer.status_code)
    return answer.ok


def _with_smtp(to: str, subject: str, html: str, text: str) -> bool:
    mail = MIMEMultipart("alternative")
    mail["Subject"], mail["From"], mail["To"] = subject, f"{SENDER_NAME} <{settings.SENDER_EMAIL}>", to
    mail.attach(MIMEText(text, "plain"))
    mail.attach(MIMEText(html, "html"))
    with smtplib.SMTP("smtp-relay.brevo.com", 587, timeout=8) as server:
        server.starttls()
        server.login(settings.BREVO_SMTP_LOGIN, settings.BREVO_SMTP_PASSWORD)
        server.send_message(mail)
    return True


def send_email(to: str, subject: str, html: str, text: str, name: Optional[str] = None) -> bool:
    if settings.DEMO_MODE or not settings.SENDER_EMAIL:
        logger.info("Email not sent (demo mode or no sender): %s", subject)
        return False
    try:
        if settings.BREVO_API_KEY and _with_api(to, subject, html, text, name or to):
            return True
        if settings.BREVO_SMTP_LOGIN and settings.BREVO_SMTP_PASSWORD:
            return _with_smtp(to, subject, html, text)
    except Exception as exc:
        logger.warning("Email failed: %s", type(exc).__name__)
    return False
