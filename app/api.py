from __future__ import annotations

from fastapi import APIRouter, File, HTTPException, Response, UploadFile

from app.contracts import ParseErrorCode, StudentTwos, UploadResult
from app.db import insert_grades, select_students_twos_less_than, select_students_twos_more_than
from app.parser import parse_grades_csv

router = APIRouter()

ERROR_STATUSES: dict[ParseErrorCode, str] = {
    ParseErrorCode.ROW_DATA_INVALID: "ROW_DATA_INVALID",
    ParseErrorCode.TABLE_HEADER_INVALID: "TABLE_HEADER_INVALID",
}


@router.post("/upload-grades", response_model=UploadResult)
def upload_grades(response: Response, file: UploadFile = File(...)) -> UploadResult:
    try:
        text = file.file.read().decode("utf-8-sig")
    except UnicodeDecodeError as e:
        raise HTTPException(status_code=400, detail="FILE IS NOT UTF-8 ENCODED.") from e

    parse_result = parse_grades_csv(text)
    rows_parsed = len(parse_result.rows)
    students_parsed = len({r.student_name for r in parse_result.rows})

    if not parse_result.error:
        status = "ok"
        insert_grades(parse_result.rows)
    else:
        response.status_code = 400
        status = f"{ERROR_STATUSES.get(parse_result.error)}, line: {parse_result.error_line}"

    return UploadResult(status=status, records_loaded=rows_parsed, students=students_parsed)


@router.get("/students/more-than-3-twos", response_model=list[StudentTwos])
def students_more_than_3_twos() -> list[StudentTwos]:
    return select_students_twos_more_than(3)


@router.get("/students/less-than-5-twos", response_model=list[StudentTwos])
def students_less_than_5_twos() -> list[StudentTwos]:
    return select_students_twos_less_than(5)
