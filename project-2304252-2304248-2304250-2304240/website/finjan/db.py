"""Native MySQL connection and transaction boundaries."""

import random
import time
from contextlib import contextmanager

import pymysql
from flask import current_app, g

PROCEDURES = {
    "checkout",
    "cancel_order",
    "update_order_status",
    "adjust_stock",
    "create_reorder",
    "receive_supplier_order",
    "cancel_supplier_order",
}


class Invalid(Exception):
    def __init__(self, message="Invalid input", status=400):
        self.message = message
        self.status = status


def connect():
    config = current_app.config
    return pymysql.connect(
        host=config["MYSQL_HOST"],
        port=config["MYSQL_PORT"],
        user=config["MYSQL_USER"],
        password=config["MYSQL_PASSWORD"],
        database=config["MYSQL_DATABASE"],
        charset="utf8mb4",
        autocommit=True,
        cursorclass=pymysql.cursors.DictCursor,
        connect_timeout=5,
        read_timeout=30,
        write_timeout=30,
        init_command="SET time_zone = '+00:00', SESSION transaction_isolation = 'READ-COMMITTED'",
    )


@contextmanager
def transaction(actor=None):
    connection = connect()
    try:
        connection.begin()
        with connection.cursor() as cursor:
            if actor is not None:
                cursor.execute("SET @finjan_actor=%s", (actor,))
            yield cursor
        connection.commit()
    except BaseException:
        connection.rollback()
        raise
    finally:
        try:
            with connection.cursor() as cursor:
                cursor.execute("SET @finjan_actor=NULL")
        finally:
            connection.close()


def select(sql, params=()):
    if "read_connection" not in g:
        g.read_connection = connect()
    with g.read_connection.cursor() as cursor:
        cursor.execute(sql, params)
        return list(cursor.fetchall())


def close_read_connection(error=None):
    connection = g.pop("read_connection", None)
    if connection is not None:
        connection.close()


def one(sql, params=()):
    rows = select(sql, params)
    return rows[0] if rows else None


def call(name, *arguments):
    if name not in PROCEDURES:
        raise ValueError("Unknown procedure")
    for attempt in range(3):
        try:
            with connect() as connection, connection.cursor() as cursor:
                cursor.execute(
                    f"CALL {name}({','.join(['%s'] * len(arguments))})", arguments
                )
                result = cursor.fetchone() if cursor.description else None
                while cursor.nextset():
                    if cursor.description:
                        cursor.fetchall()
                return result
        except pymysql.MySQLError as exc:
            if exc.args[0] not in (1205, 1213) or attempt == 2:
                raise
            time.sleep(random.uniform(0.03, 0.10) * (attempt + 1))
