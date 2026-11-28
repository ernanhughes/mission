"""Create writer_test as a direct PostgreSQL clone of writer.

The script reads the operational connection URL from C:\Projects\writer\writer.toml,
but only uses it to connect to the local PostgreSQL server and clone the
database. It never runs migrations or changes writer.

PostgreSQL requires the source database to have no open connections when it is
used as a template. The script fails closed if writer is busy. It replaces an
existing writer_test only when that database is disconnected and contains no
user-created objects or large objects.
"""

from __future__ import annotations

import sys
import tomllib
from pathlib import Path

try:
    import psycopg2
    from sqlalchemy.engine import make_url
    from psycopg2 import sql
except ImportError as exc:
    raise SystemExit(
        "Missing PostgreSQL client dependency. Run this with Writer's Python "
        "environment, which provides psycopg2 and SQLAlchemy."
    ) from exc


CONFIG_PATH = Path("C:\\Projects\\writer\\writer.toml")
SOURCE_DATABASE = "writer"
TARGET_DATABASE = "writer_test"


def connect(url, database: str):
    return psycopg2.connect(
        host=url.host,
        port=url.port or 5432,
        user=url.username,
        password=url.password,
        dbname=database,
        connect_timeout=8,
        application_name="clone_writer_to_test",
    )


def user_object_count(connection) -> int:
    """Count user relations/routines/schemas and large objects in a DB."""
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT
              (SELECT count(*)
                 FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
                WHERE n.nspname NOT IN ('pg_catalog', 'information_schema')
                  AND c.relkind IN ('r', 'p', 'v', 'm', 'S', 'f'))
            + (SELECT count(*)
                 FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace
                WHERE n.nspname NOT IN ('pg_catalog', 'information_schema'))
            + (SELECT count(*)
                 FROM pg_namespace
                WHERE nspname NOT IN
                      ('pg_catalog', 'information_schema', 'public')
                  AND nspname NOT LIKE 'pg_toast%')
            + (SELECT count(*) FROM pg_largeobject_metadata)
            """
        )
        return int(cursor.fetchone()[0])


def base_table_count(connection) -> int:
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT count(*)
              FROM information_schema.tables
             WHERE table_schema NOT IN ('pg_catalog', 'information_schema')
               AND table_type = 'BASE TABLE'
            """
        )
        return int(cursor.fetchone()[0])


def main() -> int:
    if not CONFIG_PATH.is_file():
        raise SystemExit(f"Writer config not found: {CONFIG_PATH}")

    config = tomllib.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    try:
        url = make_url(config["database"]["url"])
    except (KeyError, TypeError, ValueError) as exc:
        raise SystemExit("Could not read database.url from writer.toml") from exc

    if url.get_backend_name() != "postgresql":
        raise SystemExit("Refusing: writer.toml does not configure PostgreSQL")
    if url.database != SOURCE_DATABASE:
        raise SystemExit(
            f"Refusing: writer.toml selects {url.database!r}, expected 'writer'"
        )
    if url.username != "writer":
        raise SystemExit(
            f"Refusing: configured role is {url.username!r}, expected 'writer'"
        )

    admin = connect(url, "postgres")
    admin.autocommit = True
    try:
        with admin.cursor() as cursor:
            cursor.execute(
                "SELECT rolcreatedb FROM pg_roles WHERE rolname = %s",
                (url.username,),
            )
            role = cursor.fetchone()
            if not role or not role[0]:
                raise SystemExit(
                    "The configured writer role lacks CREATEDB permission. "
                    "Have a PostgreSQL administrator run this clone."
                )

            cursor.execute(
                """
                SELECT r.rolname
                  FROM pg_database d
                  JOIN pg_roles r ON r.oid = d.datdba
                 WHERE d.datname = %s
                """,
                (SOURCE_DATABASE,),
            )
            source_owner = cursor.fetchone()
            if not source_owner or source_owner[0] != "writer":
                raise SystemExit("Refusing: operational writer is not owned by writer")

            cursor.execute(
                "SELECT 1 FROM pg_database WHERE datname = %s",
                (SOURCE_DATABASE,),
            )
            if not cursor.fetchone():
                raise SystemExit("Operational database 'writer' was not found")

            cursor.execute(
                "SELECT 1 FROM pg_database WHERE datname = %s",
                (TARGET_DATABASE,),
            )
            target_exists = cursor.fetchone() is not None

        if target_exists:
            with admin.cursor() as cursor:
                cursor.execute(
                    "SELECT count(*) FROM pg_stat_activity WHERE datname = %s",
                    (TARGET_DATABASE,),
                )
                target_sessions = int(cursor.fetchone()[0])
            if target_sessions:
                raise SystemExit(
                    f"Refusing to replace writer_test: it has {target_sessions} "
                    "open connection(s). Close them and retry."
                )

            target_check = connect(url, TARGET_DATABASE)
            try:
                objects = user_object_count(target_check)
            finally:
                target_check.close()
            if objects:
                raise SystemExit(
                    "Refusing to replace writer_test: it contains "
                    f"{objects} user-created object(s) or large object(s). "
                    "Move/rename it or empty it deliberately, then retry."
                )

        source_check = connect(url, SOURCE_DATABASE)
        try:
            source_tables = base_table_count(source_check)
        finally:
            source_check.close()

        with admin.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM pg_stat_activity WHERE datname = %s",
                (SOURCE_DATABASE,),
            )
            source_sessions = int(cursor.fetchone()[0])
            if source_sessions:
                raise SystemExit(
                    f"Cannot clone writer: {source_sessions} connection(s) are "
                    "still open. Pause Writer and other clients, then retry. "
                    "This script will not disconnect them."
                )

            if target_exists:
                cursor.execute(
                    sql.SQL("DROP DATABASE {}")
                    .format(sql.Identifier(TARGET_DATABASE))
                )
                print("Removed the verified empty writer_test database.")

            cursor.execute(
                sql.SQL("CREATE DATABASE {} WITH TEMPLATE {} OWNER {}")
                .format(
                    sql.Identifier(TARGET_DATABASE),
                    sql.Identifier(SOURCE_DATABASE),
                    sql.Identifier("writer"),
                )
            )

        test_connection = connect(url, TARGET_DATABASE)
        try:
            test_tables = base_table_count(test_connection)
        finally:
            test_connection.close()

        with admin.cursor() as cursor:
            cursor.execute(
                "SELECT pg_database_size(%s), pg_database_size(%s)",
                (SOURCE_DATABASE, TARGET_DATABASE),
            )
            source_size, test_size = cursor.fetchone()

        print(f"Created direct PostgreSQL clone: {SOURCE_DATABASE} -> {TARGET_DATABASE}")
        print(f"Base tables: source={source_tables}, test={test_tables}")
        print(
            "Database sizes: "
            f"source={source_size / (1024**3):.2f} GiB, "
            f"test={test_size / (1024**3):.2f} GiB"
        )
        if source_tables != test_tables or source_size != test_size:
            print(
                "WARNING: table count or allocated size differs; investigate "
                "before using writer_test for qualification."
            )
            return 2
        return 0
    finally:
        admin.close()


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except psycopg2.Error as exc:
        # Avoid printing connection details or the configured password.
        message = getattr(exc, "pgerror", None) or str(exc).splitlines()[0]
        print(f"PostgreSQL clone failed: {message}", file=sys.stderr)
        raise SystemExit(1)
