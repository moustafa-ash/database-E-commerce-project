from datetime import UTC, datetime, timedelta
from functools import wraps

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from flask import abort
from flask_login import UserMixin, current_user

from . import db
from . import validation as v

hasher = PasswordHasher()
DUMMY_HASH = hasher.hash("Dummy account verification")


class User(UserMixin):
    def __init__(self, row):
        self.id = row["user_id"]
        self.role = row["role"]
        self.locale = row["preferred_locale"]
        self.version = row["session_version"]

    def get_id(self):
        return f"{self.id}:{self.version}"


def load_user(identifier):
    try:
        user_id, version = map(int, identifier.split(":"))
    except (ValueError, AttributeError):
        return None
    row = db.one(
        "SELECT * FROM users WHERE user_id=%s AND is_active AND session_version=%s",
        (user_id, version),
    )
    return User(row) if row else None


def verify(hash_value, password):
    try:
        return hasher.verify(hash_value, password)
    except (VerificationError, InvalidHashError):
        return False


def authenticate(email, password):
    now = datetime.now(UTC).replace(tzinfo=None)
    with db.transaction() as cursor:
        cursor.execute("SELECT * FROM users WHERE email=%s FOR UPDATE", (email,))
        row = cursor.fetchone()
        valid = verify(row["password_hash"] if row else DUMMY_HASH, password[:128])
        if (
            not row
            or not row["is_active"]
            or (row["locked_until"] and row["locked_until"] > now)
        ):
            return None
        if not valid or len(password) > 128:
            failures = 1 if row["locked_until"] else row["failed_logins"] + 1
            locked = now + timedelta(minutes=15) if failures >= 5 else None
            cursor.execute(
                "UPDATE users SET failed_logins=%s,locked_until=%s WHERE user_id=%s",
                (failures, locked, row["user_id"]),
            )
            return None
        cursor.execute(
            "UPDATE users SET failed_logins=0,locked_until=NULL WHERE user_id=%s",
            (row["user_id"],),
        )
        return User(row)


def register(data, locale):
    values = (v.email(data), hasher.hash(v.password(data)), locale)
    profile = (
        v.text(data, "first_name", 80),
        v.text(data, "last_name", 80),
        v.text(data, "phone", 30),
    )
    with db.transaction() as cursor:
        cursor.execute(
            "INSERT INTO users(email,password_hash,preferred_locale) VALUES(%s,%s,%s)",
            values,
        )
        cursor.execute(
            "INSERT INTO customer_profiles(user_id,first_name,last_name,phone) VALUES(%s,%s,%s,%s)",
            (cursor.lastrowid, *profile),
        )


def role_required(role):
    def decorator(function):
        @wraps(function)
        def secured(*args, **kwargs):
            if not current_user.is_authenticated:
                from flask import redirect, url_for

                return redirect(url_for("store.login"))
            if current_user.role != role:
                abort(403)
            return function(*args, **kwargs)

        return secured

    return decorator


customer = role_required("Customer")
administrator = role_required("Admin")
