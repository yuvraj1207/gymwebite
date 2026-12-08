import re
import json

from dao.lead_dao import create_lead


class LeadValidationError(ValueError):
    pass


def validate_lead(data):
    name = data.get("full_name", "").strip()
    phone = re.sub(r"[\s()+-]", "", data.get("phone", ""))
    email = data.get("email", "").strip()
    if not name or len(name) > 100:
        raise LeadValidationError("Please enter your name (up to 100 characters).")
    if phone.startswith("+91"):
        phone = phone[3:]
    elif phone.startswith("91") and len(phone) == 12:
        phone = phone[2:]
    if not re.fullmatch(r"[6-9]\d{9}", phone):
        raise LeadValidationError("Enter a valid 10-digit Indian mobile number.")
    if email and (len(email) > 100 or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email)):
        raise LeadValidationError("Enter a valid email address or leave it blank.")
    goal = data.get("fitness_goal", "")[:100]
    plan = data.get("membership_plan", "")[:50]
    attribution = data.get("utm", {})
    keys = ("utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content")
    attribution = {key: str(attribution.get(key, "")).strip()[:100] for key in keys if attribution.get(key)}
    source = attribution.get("utm_source", "website")
    return {
        "full_name": name,
        "phone": phone,
        "email": email or None,
        "fitness_goal": goal,
        "membership_plan": plan,
        "source": source,
        "utm_data": json.dumps(attribution, separators=(",", ":")) if attribution else None,
    }


def save_lead(db, validated_lead):
    create_lead(db, validated_lead)
