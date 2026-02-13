from __future__ import annotations

import csv
import io
from datetime import datetime

from app.contracts import (
    DATE_COLUMN,
    GRADE_COLUMN,
    GROUP_NAME_COLUMN,
    STUDENT_NAME_COLUMN,
    GradeRecord,
    ParseErrorCode,
    TableParseResult,
)


def parse_grades_csv(text: str) -> TableParseResult:
    reader = csv.reader(io.StringIO(text), delimiter=";")

    try:
        header = next(reader)
        header = [col.strip() for col in header]
        date_idx = header.index(DATE_COLUMN)
        group_idx = header.index(GROUP_NAME_COLUMN)
        name_idx = header.index(STUDENT_NAME_COLUMN)
        grade_idx = header.index(GRADE_COLUMN)
    except (StopIteration, ValueError):
        return TableParseResult(error=ParseErrorCode.TABLE_HEADER_INVALID, error_line=1, rows=[])

    rows: list[GradeRecord] = []
    for line_no, row in enumerate(reader, start=2):
        try:
            row = [col.strip() for col in row]
            date = datetime.strptime(row[date_idx], "%d.%m.%Y").date()
            record = GradeRecord(
                grade_date=date,
                student_group=row[group_idx],
                student_name=row[name_idx],
                grade=int(row[grade_idx]),
            )
            rows.append(record)
        except (ValueError, IndexError):
            return TableParseResult(
                error=ParseErrorCode.ROW_DATA_INVALID, error_line=line_no, rows=[]
            )

    return TableParseResult(rows=rows)
