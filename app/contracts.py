from __future__ import annotations

from datetime import date
from enum import Enum

from pydantic import BaseModel, Field

DATE_COLUMN = "Дата"
GROUP_NAME_COLUMN = "Номер группы"
STUDENT_NAME_COLUMN = "ФИО"
GRADE_COLUMN = "Оценка"


class UploadResult(BaseModel):
    status: str
    records_loaded: int
    students: int


class StudentTwos(BaseModel):
    full_name: str
    count_twos: int


class ParseErrorCode(str, Enum):
    TABLE_HEADER_INVALID = "table_header_invalid"
    ROW_DATA_INVALID = "row_data_invalid"


class GradeRecord(BaseModel):
    grade_date: date
    student_group: str = Field(min_length=1)
    student_name: str = Field(min_length=1)
    grade: int = Field(ge=2, le=5)


class TableParseResult(BaseModel):
    error: ParseErrorCode | None = None
    error_line: int | None = None
    rows: list[GradeRecord]
