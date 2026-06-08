"""Експорт даних через Strategy (lab4) — вибір у випадайці."""

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from export_service import STRATEGIES, run_export

export_bp = Blueprint("export", __name__, url_prefix="/export")

STRATEGY_LABELS = {
    "console": "Консоль",
    "kafka": "Kafka",
    "redis": "Redis",
    "firebase": "Firebase Analytics",
}


@export_bp.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        return render_template(
            "export/index.html",
            strategies=STRATEGIES,
            labels=STRATEGY_LABELS,
            default_limit=20,
        )

    strategy = request.form.get("strategy", "console").strip().lower()
    if strategy not in STRATEGIES:
        flash("Невідома стратегія виводу.", "error")
        return redirect(url_for("export.index"))

    try:
        limit = int(request.form.get("limit", 20))
        limit = max(1, min(limit, 500))
    except ValueError:
        limit = 20

    try:
        result = run_export(strategy=strategy, limit=limit)
    except Exception as exc:
        flash(f"Помилка експорту: {exc}", "error")
        return redirect(url_for("export.index"))

    session["export_result"] = {
        "strategy": result.strategy,
        "count": result.count,
        "message": result.message,
        "web_lines": result.web_lines,
        "show_in_web": result.show_in_web,
        "firebase_console_url": result.firebase_console_url,
    }
    flash(result.message, "success")
    return redirect(url_for("export.result"))


@export_bp.route("/result")
def result():
    data = session.pop("export_result", None)
    if data is None:
        flash("Спочатку запустіть експорт.", "error")
        return redirect(url_for("export.index"))

    return render_template(
        "export/result.html",
        strategy=data["strategy"],
        label=STRATEGY_LABELS.get(data["strategy"], data["strategy"]),
        count=data["count"],
        message=data["message"],
        web_lines=data["web_lines"],
        show_in_web=data["show_in_web"],
        firebase_console_url=data.get("firebase_console_url", ""),
    )
