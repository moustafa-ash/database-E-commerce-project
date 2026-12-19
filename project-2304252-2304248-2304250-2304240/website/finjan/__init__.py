import os
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, abort, g, redirect, render_template, request, session, url_for
from flask_babel import Babel, gettext
from flask_login import LoginManager, current_user
from flask_wtf.csrf import CSRFError, CSRFProtect
from pymysql import MySQLError

from . import admin, routes
from .accounts import load_user
from .db import Invalid, close_read_connection

ROOT = Path(__file__).resolve().parent.parent
login = LoginManager()


def create_app(config=None):
    load_dotenv(ROOT / ".env")
    app = Flask(__name__, instance_path=str(ROOT / "instance"))
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("FINJAN_SECRET_KEY"),
        MYSQL_HOST=os.environ.get("MYSQL_HOST", "127.0.0.1"),
        MYSQL_PORT=int(os.environ.get("MYSQL_PORT", "3306")),
        MYSQL_DATABASE=os.environ.get("MYSQL_DATABASE", "finjan"),
        MYSQL_USER=os.environ.get("MYSQL_USER", "finjan_app"),
        MYSQL_PASSWORD=os.environ.get("MYSQL_PASSWORD"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SECURE=os.environ.get("FINJAN_LOCAL_HTTP") != "1",
        SESSION_COOKIE_SAMESITE="Lax",
        PERMANENT_SESSION_LIFETIME=timedelta(minutes=60),
        SESSION_REFRESH_EACH_REQUEST=False,
        MAX_CONTENT_LENGTH=4 * 1024 * 1024,
        MAX_FORM_MEMORY_SIZE=64 * 1024,
        BABEL_DEFAULT_TIMEZONE="Africa/Cairo",
    )
    if config:
        app.config.update(config)
    if any(
        not app.config[key] or app.config[key].startswith("replace-")
        for key in ("SECRET_KEY", "MYSQL_PASSWORD")
    ):
        raise RuntimeError("Configure FINJAN_SECRET_KEY and MYSQL_PASSWORD locally.")
    if app.testing and app.config["MYSQL_DATABASE"] != "finjan_test":
        raise RuntimeError("Integration tests may only access finjan_test.")
    if app.testing:
        app.instance_path = str(ROOT / "instance" / "test")
    if not app.testing and app.config["MYSQL_DATABASE"] != "finjan":
        raise RuntimeError("Development must use finjan.")
    Babel(app, locale_selector=lambda: getattr(g, "locale", "en"))
    login.init_app(app, add_context_processor=False)
    login.user_loader(load_user)
    CSRFProtect(app)
    app.teardown_appcontext(close_read_connection)

    @app.url_value_preprocessor
    def locale(endpoint, values):
        g.locale = (
            request.path.split("/", 2)[1]
            if request.path.split("/", 2)[1] in ("en", "ar")
            else "en"
        )
        if values and "locale" in values:
            requested = values.pop("locale")
            if requested not in ("en", "ar"):
                abort(404)
            g.locale = requested
            session["locale"] = g.locale

    @app.url_defaults
    def localized_url(endpoint, values):
        if app.url_map.is_endpoint_expecting(endpoint, "locale"):
            values.setdefault(
                "locale", getattr(g, "locale", session.get("locale", "en"))
            )

    @app.context_processor
    def shared():
        def label(row, name="name"):
            return row[f"{name}_{getattr(g, 'locale', 'en')}"]

        def image_url(path):
            if path and path.startswith("uploads/"):
                return url_for("admin.upload", filename=path.split("/")[-1])
            return url_for("static", filename=path or "images/placeholder.webp")

        # Resolve the user only when a template needs it, including when MySQL is unavailable.
        return dict(
            locale=getattr(g, "locale", "en"),
            label=label,
            image_url=image_url,
            current_user=current_user,
        )

    @app.get("/")
    def index():
        language = (
            current_user.locale
            if current_user.is_authenticated
            else session.get("locale", "en")
        )
        return redirect(url_for("store.catalog", locale=language))

    @login.unauthorized_handler
    def unauthorized():
        return redirect(url_for("store.login"))

    @app.errorhandler(Invalid)
    def invalid(error):
        return render_template(
            "error.html", message=gettext(error.message)
        ), error.status

    @app.errorhandler(MySQLError)
    def database_error(error):
        code = error.args[0]
        if code == 1644:
            message = routes.SQL_ERRORS.get(error.args[1], "Operation rejected")
            return render_template("error.html", message=gettext(message)), 409
        if code in (1062, 1048, 1264, 1366, 1406, 1452, 3819):
            return render_template(
                "error.html", message=gettext("Invalid or duplicate data")
            ), 400
        app.logger.error("database failure code=%s endpoint=%s", code, request.endpoint)
        return render_template(
            "error.html", message=gettext("Service unavailable")
        ), 503

    @app.errorhandler(CSRFError)
    def csrf_error(error):
        return render_template(
            "error.html", message=gettext("Invalid or expired form")
        ), 400

    for status in (400, 403, 404, 405, 413, 500):
        app.register_error_handler(
            status,
            lambda error: (
                render_template(
                    "error.html",
                    message=gettext(
                        {
                            400: "Invalid input",
                            403: "Access denied",
                            404: "Page not found",
                            405: "Method not allowed",
                            413: "File too large",
                            500: "Service unavailable",
                        }[error.code]
                    ),
                ),
                error.code,
            ),
        )

    @app.after_request
    def headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "same-origin"
        response.headers["Cache-Control"] = "no-store"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
        )
        return response

    app.register_blueprint(routes.bp, url_prefix="/<locale>")
    app.register_blueprint(admin.bp, url_prefix="/<locale>/admin")
    return app
