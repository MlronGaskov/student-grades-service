from __future__ import annotations

from datetime import date

import psycopg
from testcontainers.postgres import PostgresContainer

from app.contracts import GradeRecord
from app.db import insert_grades, select_students_twos_less_than, select_students_twos_more_than
from tests.conftest import container_dsn


def test_insert_grades_dedup_students_and_groups(db_env, pg_container: PostgresContainer):
    dsn = container_dsn(pg_container)

    insert_grades([])
    _assert_table_counts(dsn, students=0, groups=0, grades=0)

    records = (
        _generate_records(4, "group_1", "student_1", 2)
        + _generate_records(1, "group_1", "student_2", 3)
        + _generate_records(3, "group_2", "student_1", 2)
    )
    insert_grades(records)
    _assert_table_counts(dsn, students=2, groups=2, grades=8)

    records = (
        _generate_records(4, "group_1", "student_1", 2)
        + _generate_records(1, "group_1", "student_2", 3)
        + _generate_records(3, "group_3", "student_3", 2)
        + _generate_records(3, "group_4", "student_4", 2)
    )
    insert_grades(records)
    _assert_table_counts(dsn, students=4, groups=4, grades=19)


def test_select_students_twos_more_than(db_env):
    records = (
        _generate_records(4, "group_1", "student_1", 2)
        + _generate_records(8, "group_2", "student_2", 2)
        + _generate_records(4, "group_3", "student_3", 4)
    )
    insert_grades(records)

    _assert_students_twos(
        select_students_twos_more_than(3),
        expected=[
            {"full_name": "student_1", "count_twos": 4},
            {"full_name": "student_2", "count_twos": 8},
        ],
    )


def test_select_students_twos_less_than(db_env):
    records = (
        _generate_records(7, "group_1", "student_1", 2)
        + _generate_records(4, "group_2", "student_2", 2)
        + _generate_records(4, "group_3", "student_3", 4)
    )
    insert_grades(records)

    _assert_students_twos(
        select_students_twos_less_than(5),
        expected=[
            {"full_name": "student_2", "count_twos": 4},
            {"full_name": "student_3", "count_twos": 0},
        ],
    )


def _assert_students_twos(res: list, expected: list[dict]) -> None:
    assert sorted([r.model_dump() for r in res], key=lambda d: d["full_name"]) == expected


def _count(conn_dsn: str, sql: str, params: tuple = ()) -> int:
    with psycopg.connect(conn_dsn) as conn, conn.cursor() as cur:
        cur.execute(sql, params)
        row = cur.fetchone()
        assert row is not None
        return int(row[0])


def _assert_table_counts(dsn: str, *, students: int, groups: int, grades: int) -> None:
    assert _count(dsn, "SELECT COUNT(*) FROM students") == students
    assert _count(dsn, "SELECT COUNT(*) FROM groups") == groups
    assert _count(dsn, "SELECT COUNT(*) FROM grades") == grades


def _generate_records(n: int, group: str, student: str, grade: int) -> list[GradeRecord]:
    return [
        GradeRecord(
            grade_date=date(2025, 1, 1),
            student_group=group,
            student_name=student,
            grade=grade,
        )
        for _ in range(n)
    ]
