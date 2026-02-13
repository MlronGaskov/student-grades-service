from __future__ import annotations

import os
import subprocess
from pathlib import Path
from urllib.parse import quote_plus

import psycopg
import pytest
from testcontainers.postgres import PostgresContainer


def container_dsn(pg_container: PostgresContainer) -> str:
    host = pg_container.get_container_host_ip()
    port = pg_container.get_exposed_port(5432)
    name = pg_container.dbname
    user = pg_container.username
    password = pg_container.password
    return f"host={host} port={port} dbname={name} user={user} password={password}"


@pytest.fixture(scope="session")
def pg_container():
    with PostgresContainer("postgres:18-trixie") as pg:
        yield pg


@pytest.fixture(scope="session")
def apply_migrations(pg_container: PostgresContainer) -> None:
    host = pg_container.get_container_host_ip()
    port = pg_container.get_exposed_port(5432)
    db = pg_container.dbname
    user = pg_container.username
    password = quote_plus(pg_container.password)

    env = os.environ.copy()
    env["DATABASE_URL"] = f"postgresql+psycopg://{user}:{password}@{host}:{port}/{db}"

    root = Path(__file__).resolve().parents[1]
    alembic_ini = root / "alembic.ini"

    subprocess.check_call(
        ["alembic", "-c", str(alembic_ini), "upgrade", "head"],
        env=env,
        cwd=str(root),
    )


@pytest.fixture()
def db_env(pg_container: PostgresContainer, apply_migrations, clean_db) -> None:
    os.environ["DB_HOST"] = pg_container.get_container_host_ip()
    os.environ["DB_PORT"] = str(pg_container.get_exposed_port(5432))
    os.environ["DB_NAME"] = pg_container.dbname
    os.environ["DB_USER"] = pg_container.username
    os.environ["DB_PASSWORD"] = pg_container.password


@pytest.fixture()
def clean_db(pg_container: PostgresContainer, apply_migrations) -> None:
    with psycopg.connect(container_dsn(pg_container)) as conn, conn.cursor() as cur:
        cur.execute("TRUNCATE TABLE grades, students, groups RESTART IDENTITY CASCADE;")
        conn.commit()
