from flask import Blueprint, current_app, render_template

from config.database import get_db
from dao.lead_dao import list_membership_plans

main = Blueprint("main", __name__)


@main.get("/")
def index():
    plans = []
    try:
        plans = list_membership_plans(get_db())
    except Exception:
        current_app.logger.exception("Unable to load membership plans")
    return render_template("index.html", plans=plans)
