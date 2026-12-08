import os

from dotenv import load_dotenv
from flask import Flask, flash, redirect, request, session, url_for
from flask_wtf.csrf import CSRFProtect

from config.database import close_db, get_db
from controllers.main_controller import main
from controllers.lead_controller import lead

if os.path.exists(".env.local"):
    load_dotenv(".env.local")
load_dotenv()

is_vercel = os.getenv("VERCEL") == "1"
is_production = is_vercel or os.getenv("FLASK_ENV") == "production"
app = Flask(
    __name__,
    static_folder=None if is_vercel else "public",
    static_url_path=None if is_vercel else "",
)
secret_key = os.getenv("SECRET_KEY")
if is_production and not secret_key:
    raise RuntimeError("SECRET_KEY must be set in production")

app.config.update(
    SECRET_KEY=secret_key or "local-development-only-change-me",
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=is_production or os.getenv("COOKIE_SECURE", "false").lower() == "true",
    WHATSAPP_NUMBER="".join(filter(str.isdigit, os.getenv("WHATSAPP_NUMBER", ""))),
    WHATSAPP_MESSAGE=os.getenv(
        "WHATSAPP_MESSAGE",
        "Hello FitZone, I would like to know more about your gym membership and free trial.",
    ).strip(),
    INSTAGRAM_URL=os.getenv("INSTAGRAM_URL", "").strip(),
    FACEBOOK_URL=os.getenv("FACEBOOK_URL", "").strip(),
    GOOGLE_MAPS_EMBED_URL=os.getenv("GOOGLE_MAPS_EMBED_URL", "").strip(),
    GYM_PHONE_DISPLAY=os.getenv("GYM_PHONE_DISPLAY", "").strip(),
    GYM_ADDRESS=os.getenv("GYM_ADDRESS", "Goa, India").strip(),
    GA4_MEASUREMENT_ID=os.getenv("GA4_MEASUREMENT_ID", "").strip(),
    META_PIXEL_ID=os.getenv("META_PIXEL_ID", "").strip(),
)
CSRFProtect(app)
app.register_blueprint(main)
app.register_blueprint(lead)
app.teardown_appcontext(close_db)


@app.before_request
def capture_campaign_source():
    keys = ("utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content")
    attribution = {key: request.args.get(key, "").strip()[:100] for key in keys}
    attribution = {key: value for key, value in attribution.items() if value}
    if attribution:
        session["utm"] = attribution


@app.errorhandler(404)
def not_found(_error):
    flash("That page could not be found.", "error")
    return redirect(url_for("main.index"))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=os.getenv("FLASK_DEBUG", "false").lower() == "true")
