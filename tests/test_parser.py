from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from app.contracts import GradeRecord, ParseErrorCode, TableParseResult
from app.parser import parse_grades_csv


def test_valid_csv() -> None:
    dt = date(2025, 3, 11)
    expected = [
        GradeRecord(grade_date=dt, student_group="101Б", student_name="Курочка Владимир", grade=2),
        GradeRecord(grade_date=dt, student_group="102Б", student_name="Москвичев Андрей", grade=3),
        GradeRecord(grade_date=dt, student_group="103М", student_name="Глеб Александр", grade=2),
        GradeRecord(grade_date=dt, student_group="101Б", student_name="Курочка Владимир", grade=2),
        GradeRecord(grade_date=dt, student_group="101Б", student_name="Курочка Владимир", grade=2),
        GradeRecord(grade_date=dt, student_group="101Б", student_name="Курочка Владимир", grade=2),
        GradeRecord(grade_date=dt, student_group="101Б", student_name="Курочка Владимир", grade=2),
    ]

    assert parse_grades_csv(_read_file("valid.csv")) == TableParseResult(rows=expected)


def test_empty_csv_is_header_invalid() -> None:
    _assert_error("empty.csv", error=ParseErrorCode.TABLE_HEADER_INVALID, line=1)


def test_bad_header_csv() -> None:
    _assert_error("bad_header.csv", error=ParseErrorCode.TABLE_HEADER_INVALID, line=1)


@pytest.mark.parametrize(
    ("filename", "line"),
    [
        ("bad_row_invalid_date.csv", 3),
        ("bad_row_grade_not_int.csv", 4),
        ("bad_row_grade_out_of_range.csv", 2),
        ("bad_row_missing_field.csv", 4),
        ("bad_row_missing_name.csv", 3),
        ("bad_row_missing_group.csv", 2),
    ],
)
def test_bad_rows(filename: str, line: int) -> None:
    _assert_error(filename, error=ParseErrorCode.ROW_DATA_INVALID, line=line)


def test_big_generated_csv(tmp_path: Path) -> None:
    file_path = tmp_path / "big.csv"

    header = "Дата;Номер группы;ФИО;Оценка\n"
    groups = ["group_1", "group_2", "group_3", "group_4"]
    students = ["student_1", "student_2", "student_3", "student_4"]

    n_rows = 50_000

    with file_path.open("w", encoding="utf-8", newline="") as f:
        f.write(header)
        for i in range(n_rows):
            group = groups[i % len(groups)]
            student = students[(i // len(groups)) % len(students)]
            grade = 2 + (i % 4)
            f.write(f"01.01.2026;{group};{student};{grade}\n")

    text = file_path.read_text(encoding="utf-8")
    result = parse_grades_csv(text)

    assert result.error is None
    assert result.error_line is None
    assert result.rows is not None
    assert len(result.rows) == n_rows


def _read_file(name: str) -> str:
    return (Path(__file__).resolve().parent / "csv_data" / name).read_text(encoding="utf-8")


def _assert_error(filename: str, error: ParseErrorCode, line: int | None = None) -> None:
    assert parse_grades_csv(_read_file(filename)) == TableParseResult(
        error=error, error_line=line, rows=[]
    )
