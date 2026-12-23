"""Student Expense Manager - Flask application factory."""
import os

from flask import (Flask, flash, jsonify, redirect, render_template, request,
                   url_for)

from . import db, models


def create_app(config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-secret-change-me"),
        DATABASE_URL=os.environ.get("DATABASE_URL", "sqlite:///expenses.db"),
    )
    if config:
        app.config.update(config)

    db.init_app(app)

    @app.route("/")
    def index():
        selected = request.args.get("category", "")
        search = request.args.get("search", "").strip()
        date_from = request.args.get("date_from", "").strip()
        date_to = request.args.get("date_to", "").strip()
        return render_template(
            "index.html",
            expenses=models.list_expenses(
                selected or None, search or None, date_from or None, date_to or None
            ),
            summary=models.get_summary(),
            categories=models.CATEGORIES,
            selected=selected,
            search=search,
            date_from=date_from,
            date_to=date_to,
            today=models.date.today().isoformat(),
        )

    @app.route("/add", methods=["POST"])
    def add():
        data, errors = models.validate_expense(request.form)
        if errors:
            for message in errors:
                flash(message, "error")
        else:
            models.add_expense(data)
            flash("Expense added.", "success")
        return redirect(url_for("index"))

    @app.route("/delete/<int:expense_id>", methods=["POST"])
    def delete(expense_id):
        if models.delete_expense(expense_id):
            flash("Expense deleted.", "success")
        else:
            flash("Expense not found.", "error")
        return redirect(url_for("index"))

    @app.route("/edit/<int:expense_id>", methods=["POST"])
    def edit(expense_id):
        if models.get_expense(expense_id) is None:
            flash("Expense not found.", "error")
            return redirect(url_for("index"))
        data, errors = models.validate_expense(request.form)
        if errors:
            for message in errors:
                flash(message, "error")
        else:
            models.update_expense(expense_id, data)
            flash("Expense updated.", "success")
        return redirect(url_for("index"))

    @app.route("/api/expenses")
    def api_expenses():
        category = request.args.get("category") or None
        search = (request.args.get("search") or "").strip() or None
        date_from = (request.args.get("date_from") or "").strip() or None
        date_to = (request.args.get("date_to") or "").strip() or None
        return jsonify(models.list_expenses(category, search, date_from, date_to))

    @app.route("/api/expenses", methods=["POST"])
    def api_create_expense():
        payload = request.get_json(silent=True) or {}
        data, errors = models.validate_expense(payload)
        if errors:
            return jsonify(errors=errors), 400
        models.add_expense(data)
        created = models.list_expenses()[0]
        return jsonify(created), 201

    @app.route("/api/expenses/<int:expense_id>")
    def api_expense_detail(expense_id):
        expense = models.get_expense(expense_id)
        if expense is None:
            return jsonify(error="Expense not found."), 404
        return jsonify(expense)

    @app.route("/api/expenses/<int:expense_id>", methods=["PUT"])
    def api_update_expense(expense_id):
        if models.get_expense(expense_id) is None:
            return jsonify(error="Expense not found."), 404
        payload = request.get_json(silent=True) or {}
        data, errors = models.validate_expense(payload)
        if errors:
            return jsonify(errors=errors), 400
        models.update_expense(expense_id, data)
        return jsonify(models.get_expense(expense_id)), 200

    @app.route("/api/expenses/<int:expense_id>", methods=["DELETE"])
    def api_delete_expense(expense_id):
        if not models.delete_expense(expense_id):
            return jsonify(error="Expense not found."), 404
        return jsonify(status="deleted"), 200

    @app.route("/api/summary")
    def api_summary():
        return jsonify(models.get_summary())

    @app.route("/api/categories")
    def api_categories():
        return jsonify(models.CATEGORIES)

    @app.route("/health")
    def health():
        """Used by Docker HEALTHCHECK and monitoring."""
        try:
            db.get_db().query("SELECT 1 AS ok")
            return jsonify(status="ok"), 200
        except Exception as exc:  # pragma: no cover
            return jsonify(status="error", detail=str(exc)), 503

    return app
