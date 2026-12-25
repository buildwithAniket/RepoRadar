"""Email delivery for RepoRadar digests, over Gmail SMTP with an app password.

Logs a warning and skips the email when credentials are missing or sending
fails; it never crashes the pipeline.
"""

from __future__ import annotations

import os
from pathlib import Path


def _load_env_file() -> None:
    env_path = Path(__file__).resolve().parent.parent / ".env"
    if env_path.is_file():
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, val = line.split("=", 1)
                key, val = key.strip(), val.strip()
                if key and val and key not in os.environ:
                    os.environ[key] = val


def send_digest_email(subject: str, body: str, recipient: str | None = None) -> bool:
    """Send the digest via Gmail SMTP. Returns True on success."""
    from logger import log

    _load_env_file()
    user = os.environ.get("GMAIL_USER")
    password = os.environ.get("GMAIL_APP_PASSWORD")
    to_email = recipient or user

    if not user or not password:
        log.warning("GMAIL_USER or GMAIL_APP_PASSWORD not set. Email skipped.")
        return False

    import smtplib
    from email.message import EmailMessage

    msg = EmailMessage()
    msg.set_content(body)
    msg["Subject"] = subject
    msg["From"] = user
    msg["To"] = to_email

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(user, password)
            server.send_message(msg)
        log.info("Digest emailed to %s via SMTP", to_email)
        return True
    except Exception as e:
        log.error("Failed to send email via SMTP: %s", e)
        return False
