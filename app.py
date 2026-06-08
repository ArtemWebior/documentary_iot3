"""Лабораторна 3 — веб-додаток MVC (Uklon, варіант 11).

Запуск:
    python app.py
"""

import bootstrap  # noqa: F401  — додає lab2 до sys.path

from flask import Flask, redirect, url_for

from bll.container import Container
from controllers.export_ctrl import export_bp
from controllers.orders import orders_bp


def create_app() -> Flask:
    app = Flask(
        __name__,
        template_folder="views/templates",
        static_folder="static",
    )
    app.secret_key = "uklon-lab3-dev"

    container = Container()
    container.database().create_schema()
    service = container.uklon_service()
    service.normalize_customer_names()
    app.extensions["uklon_service"] = service

    app.register_blueprint(orders_bp)
    app.register_blueprint(export_bp)

    @app.route("/")
    def home():
        return redirect(url_for("orders.index"))

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True, port=5000)
