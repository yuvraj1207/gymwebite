from datetime import datetime, timedelta, timezone
import json
import os

from flask import current_app
import requests

IST = timezone(timedelta(hours=5, minutes=30))
DEFAULT_API_VERSION = "v22.0"
DEFAULT_TEMPLATE_LANGUAGE = "en_US"
REQUEST_TIMEOUT_SECONDS = 5


def _sanitize_param(value, fallback="Not provided", max_length=200):
    """Normalize text for Meta WhatsApp template parameters (no newlines/tabs/excess spaces)."""
    cleaned = " ".join(str(value or "").split()).strip()
    if not cleaned:
        cleaned = fallback
    return cleaned[:max_length]


def _format_utm_source(lead):
    source = (lead.get("source") or "website").strip()
    raw_utm = lead.get("utm_data")
    if not raw_utm:
        return _sanitize_param(source, fallback="website")
    try:
        utm = json.loads(raw_utm) if isinstance(raw_utm, str) else dict(raw_utm)
    except (TypeError, ValueError):
        return _sanitize_param(source, fallback="website")
    details = [f"{k}={v}" for k, v in utm.items() if k != "utm_source" and v]
    if details:
        return _sanitize_param(f"{source} ({', '.join(details)})", fallback="website")
    return _sanitize_param(source, fallback="website")


def send_lead_notification(lead, submitted_at=None):
    """Send a template notification via Meta WhatsApp Business Cloud API.

    Returns a status dict and never raises so a notification failure never
    affects an already-saved lead.
    """
    access_token = os.getenv("WHATSAPP_ACCESS_TOKEN", "").strip()
    phone_number_id = os.getenv("WHATSAPP_PHONE_NUMBER_ID", "").strip()
    recipient = "".join(filter(str.isdigit, os.getenv("WHATSAPP_NOTIFICATION_TO", "")))
    template_name = os.getenv("WHATSAPP_TEMPLATE_NAME", "").strip()
    template_language = (
        os.getenv("WHATSAPP_TEMPLATE_LANGUAGE", DEFAULT_TEMPLATE_LANGUAGE).strip()
        or DEFAULT_TEMPLATE_LANGUAGE
    )
    api_version = (
        os.getenv("WHATSAPP_API_VERSION", DEFAULT_API_VERSION).strip()
        or DEFAULT_API_VERSION
    )

    if not all((access_token, phone_number_id, recipient, template_name)):
        current_app.logger.info(
            "WhatsApp notification skipped: Meta Cloud API credentials or template not configured."
        )
        return {"sent": False, "status": "not_configured"}

    timestamp = submitted_at or datetime.now(IST)
    formatted_time = timestamp.astimezone(IST).strftime("%d %b %Y, %I:%M %p IST")

    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": recipient,
        "type": "template",
        "template": {
            "name": template_name,
            "language": {"code": template_language},
            "components": [
                {
                    "type": "body",
                    "parameters": [
                        {"type": "text", "text": _sanitize_param(lead.get("full_name"), "Unknown")},
                        {"type": "text", "text": _sanitize_param(lead.get("phone"), "Unknown")},
                        {"type": "text", "text": _sanitize_param(lead.get("email"), "Not provided")},
                        {"type": "text", "text": _sanitize_param(lead.get("fitness_goal"), "Not specified")},
                        {"type": "text", "text": _sanitize_param(lead.get("membership_plan"), "Not specified")},
                        {"type": "text", "text": _sanitize_param(formatted_time, "Unknown")},
                        {"type": "text", "text": _format_utm_source(lead)},
                    ],
                }
            ],
        },
    }

    url = f"https://graph.facebook.com/{api_version}/{phone_number_id}/messages"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    try:
        response = requests.post(
            url,
            json=payload,
            headers=headers,
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
        if 200 <= response.status_code < 300:
            data = response.json()
            if data.get("messages"):
                current_app.logger.info(
                    "WhatsApp notification sent (http_status=%s).", response.status_code
                )
                return {"sent": True, "status": "sent"}
        current_app.logger.warning(
            "WhatsApp notification failed (http_status=%s).", response.status_code
        )
        return {"sent": False, "status": "failed"}
    except (requests.RequestException, ValueError) as exc:
        current_app.logger.warning(
            "WhatsApp notification error (%s).", type(exc).__name__
        )
        return {"sent": False, "status": "failed"}
