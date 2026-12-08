from flask import Blueprint, current_app, flash, redirect, request, session, url_for

from config.database import get_db
from services.lead_service import LeadValidationError, save_lead, validate_lead
from services.whatsapp_service import send_lead_notification

lead = Blueprint("lead", __name__)


@lead.post("/book-trial")
def book_trial():
    data = {
        key: request.form.get(key, "").strip()
        for key in ("full_name", "phone", "email", "fitness_goal", "membership_plan")
    }
    data["utm"] = session.get("utm", {})
    try:
        validated_lead = validate_lead(data)
        save_lead(get_db(), validated_lead)
    except LeadValidationError as error:
        flash(str(error), "error")
        return redirect(url_for("main.index", _anchor="trial"))
    except Exception:
        current_app.logger.exception("Lead submission failed")
        flash("We could not submit your request right now. Please try WhatsApp or call us.", "error")
        return redirect(url_for("main.index", _anchor="trial"))

    send_lead_notification(validated_lead)
    flash("Thanks! Your free trial request is in. Our team will contact you shortly.", "success")
    return redirect(url_for("main.index", _anchor="trial"))
