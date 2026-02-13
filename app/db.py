import os
from collections.abc import Iterator
from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row
from psycopg.sql import SQL

from app.contracts import GradeRecord, StudentTwos


def get_db_dsn() -> str:
    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "5432")
    name = os.getenv("DB_NAME", "grades")
    user = os.getenv("DB_USER", "user")
    password = os.getenv("DB_PASSWORD", "password")

    return f"host={host} port={port} dbname={name} user={user} password={password}"


@contextmanager
def get_conn() -> Iterator[psycopg.Connection]:
    conn = psycopg.connect(get_db_dsn())
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def insert_grades(records: list[GradeRecord]) -> None:
    if not records:
        return

    student_names = [r.student_name for r in records]
    group_names = [r.student_group for r in records]
    grade_dates = [r.grade_date for r in records]
    grades = [r.grade for r in records]

    student_names_unique = list(set(student_names))
    group_names_unique = list(set(group_names))

    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            SQL("""
            INSERT INTO students (student_name)
            SELECT x
            FROM unnest(%s::text[]) AS t(x)
            ON CONFLICT (student_name) DO NOTHING;
        """),
            (student_names_unique,),
        )

        cur.execute(
            SQL("""
            INSERT INTO groups (group_name)
            SELECT x
            FROM unnest(%s::text[]) AS t(x)
            ON CONFLICT (group_name) DO NOTHING;
        """),
            (group_names_unique,),
        )

        cur.execute(
            SQL("""
            INSERT INTO grades (grade_date, student_id, group_id, grade)
            SELECT i.grade_date, s.id, g.id, i.grade
            FROM unnest(%s::date[], %s::text[], %s::text[], %s::int[])
            AS i(grade_date, student_name, group_name, grade)
            JOIN students s ON s.student_name = i.student_name
            JOIN groups   g ON g.group_name   = i.group_name;
        """),
            (grade_dates, student_names, group_names, grades),
        )


def select_students_twos_more_than(n: int) -> list[StudentTwos]:
    sql = SQL("""
        SELECT s.student_name as full_name, COUNT(*)::int AS count_twos
        FROM grades g
        JOIN students s ON s.id = g.student_id
        WHERE g.grade = 2
        GROUP BY s.id, s.student_name
        HAVING COUNT(*) > %s;
    """)
    with get_conn() as conn, conn.cursor(row_factory=dict_row) as cur:
        cur.execute(sql, (n,))
        return [StudentTwos.model_validate(row) for row in cur.fetchall()]


def select_students_twos_less_than(n: int) -> list[StudentTwos]:
    sql = SQL("""
        SELECT s.student_name as full_name, COUNT(g.*)::int AS count_twos
        FROM students s
        LEFT JOIN grades g ON g.student_id = s.id AND g.grade = 2
        GROUP BY s.id, s.student_name
        HAVING COUNT(g.*) < %s;
    """)
    with get_conn() as conn, conn.cursor(row_factory=dict_row) as cur:
        cur.execute(sql, (n,))
        return [StudentTwos.model_validate(row) for row in cur.fetchall()]
