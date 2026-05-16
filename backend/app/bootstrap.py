from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pymysql
from sqlalchemy import inspect, text
from werkzeug.security import generate_password_hash

from .extensions import db
from .models import Utilisateur


def ensure_database_exists(app) -> None:
    connection = pymysql.connect(
        host=app.config["DB_HOST"],
        port=int(app.config["DB_PORT"]),
        user=app.config["DB_USER"],
        password=app.config["DB_PASSWORD"],
        charset="utf8mb4",
        autocommit=True,
    )
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{app.config['DB_NAME']}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
    finally:
        connection.close()


def bootstrap_real_data(app) -> None:
    ensure_database_exists(app)

    inspector = inspect(db.engine)
    if "programmes" not in inspector.get_table_names():
        import_sql_dump(app)
        inspector = inspect(db.engine)

    if "programmes" in inspector.get_table_names():
        count = db.session.execute(text("SELECT COUNT(*) FROM programmes")).scalar() or 0
        if count == 0:
            import_sql_dump(app)


def import_sql_dump(app) -> None:
    sql_file = Path(app.root_path).parent / "database" / "eduguide.sql"
    if not sql_file.exists():
        raise FileNotFoundError(f"SQL file not found: {sql_file}")

    connection = pymysql.connect(
        host=app.config["DB_HOST"],
        port=int(app.config["DB_PORT"]),
        user=app.config["DB_USER"],
        password=app.config["DB_PASSWORD"],
        database=app.config["DB_NAME"],
        charset="utf8mb4",
        autocommit=True,
    )
    try:
        with connection.cursor() as cursor:
            sql_content = sql_file.read_text(encoding="utf-8")
            for statement in split_sql_statements(sql_content):
                cursor.execute(statement)
    finally:
        connection.close()


def split_sql_statements(sql_text: str) -> Iterable[str]:
    statements: list[str] = []
    current: list[str] = []
    in_single_quote = False
    in_double_quote = False
    in_line_comment = False
    previous_char = ""

    for char in sql_text:
        if in_line_comment:
            if char == "\n":
                in_line_comment = False
            previous_char = char
            continue

        if not in_single_quote and not in_double_quote and previous_char == "-" and char == "-":
            if current:
                current.pop()
            in_line_comment = True
            previous_char = char
            continue

        if char == "'" and not in_double_quote and previous_char != "\\":
            in_single_quote = not in_single_quote
        elif char == '"' and not in_single_quote and previous_char != "\\":
            in_double_quote = not in_double_quote

        if char == ";" and not in_single_quote and not in_double_quote:
            statement = "".join(current).strip()
            if statement:
                statements.append(statement)
            current = []
        else:
            current.append(char)
        previous_char = char

    trailing = "".join(current).strip()
    if trailing:
        statements.append(trailing)
    return statements


def ensure_default_admin() -> None:
    admin = Utilisateur.query.filter_by(email="admin@eduguide.tn").first()
    if admin and admin.mot_de_passe_hash.startswith(("$2y$", "$2a$", "$2b$")):
        admin.mot_de_passe_hash = generate_password_hash("admin123")
        db.session.commit()
