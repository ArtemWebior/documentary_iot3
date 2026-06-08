"""Контролер замовлень (MVC). Вся робота з даними — через BLL."""

from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for

from bll.dto import OrderCreateDto, OrderUpdateDto
from bll.service import IUklonService

ORDER_STATUSES = ["pending", "active", "completed", "cancelled"]
PAGE_SIZE = 20


def _get_service() -> IUklonService:
    from flask import current_app

    return current_app.extensions["uklon_service"]


def _parse_form() -> dict:
    completed_raw = request.form.get("completed_at", "").strip()
    completed_at = None
    if completed_raw:
        completed_at = datetime.fromisoformat(completed_raw)

    return {
        "customer_id": int(request.form["customer_id"]),
        "driver_id": int(request.form["driver_id"]),
        "start_address": request.form["start_address"].strip(),
        "end_address": request.form["end_address"].strip(),
        "distance_km": float(request.form["distance_km"]),
        "duration_min": int(request.form["duration_min"]),
        "status": request.form["status"],
        "price": float(request.form["price"]),
        "completed_at": completed_at,
    }


def _form_choices(service: IUklonService) -> dict:
    return {
        "customers": service.list_customers(),
        "drivers": service.list_drivers(),
        "statuses": ORDER_STATUSES,
    }


orders_bp = Blueprint("orders", __name__, url_prefix="/orders")


@orders_bp.route("/")
def index():
    service = _get_service()
    total = service.total_orders()
    total_pages = max((total + PAGE_SIZE - 1) // PAGE_SIZE, 1)
    page = request.args.get("page", 1, type=int)
    page = max(1, min(page, total_pages))
    offset = (page - 1) * PAGE_SIZE
    orders = service.list_orders(limit=PAGE_SIZE, offset=offset)

    return render_template(
        "orders/index.html",
        orders=orders,
        page=page,
        total_pages=total_pages,
        total=total,
        stats=service.stats(),
    )


@orders_bp.route("/<int:order_id>")
def details(order_id: int):
    service = _get_service()
    order = service.get_order(order_id)
    if order is None:
        flash(f"Замовлення #{order_id} не знайдено.", "error")
        return redirect(url_for("orders.index"))
    return render_template("orders/details.html", order=order)


@orders_bp.route("/create", methods=["GET", "POST"])
def create():
    service = _get_service()
    choices = _form_choices(service)

    if request.method == "GET":
        return render_template("orders/form.html", order=None, **choices)

    try:
        data = OrderCreateDto(**_parse_form())
        order = service.create_order(data)
        flash(f"Замовлення #{order.id} створено.", "success")
        return redirect(url_for("orders.details", order_id=order.id))
    except (ValueError, KeyError) as exc:
        flash(str(exc), "error")
        return render_template(
            "orders/form.html",
            order=None,
            form=request.form,
            **choices,
        )


@orders_bp.route("/<int:order_id>/edit", methods=["GET", "POST"])
def edit(order_id: int):
    service = _get_service()
    order = service.get_order(order_id)
    if order is None:
        flash(f"Замовлення #{order_id} не знайдено.", "error")
        return redirect(url_for("orders.index"))

    choices = _form_choices(service)

    if request.method == "GET":
        return render_template("orders/form.html", order=order, **choices)

    try:
        data = OrderUpdateDto(**_parse_form())
        updated = service.update_order(order_id, data)
        if updated is None:
            flash(f"Замовлення #{order_id} не знайдено.", "error")
            return redirect(url_for("orders.index"))
        flash(f"Замовлення #{order_id} оновлено.", "success")
        return redirect(url_for("orders.details", order_id=order_id))
    except (ValueError, KeyError) as exc:
        flash(str(exc), "error")
        return render_template(
            "orders/form.html",
            order=order,
            form=request.form,
            **choices,
        )


@orders_bp.route("/<int:order_id>/delete", methods=["GET", "POST"])
def delete(order_id: int):
    service = _get_service()
    order = service.get_order(order_id)
    if order is None:
        flash(f"Замовлення #{order_id} не знайдено.", "error")
        return redirect(url_for("orders.index"))

    if request.method == "GET":
        return render_template("orders/delete.html", order=order)

    if service.delete_order(order_id):
        flash(f"Замовлення #{order_id} видалено.", "success")
    else:
        flash(f"Не вдалося видалити замовлення #{order_id}.", "error")
    return redirect(url_for("orders.index"))
