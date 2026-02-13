from __future__ import annotations

from pathlib import Path
from typing import Any, cast

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(db_env) -> TestClient:
    from app.main import app

    return TestClient(app)


def test_upload_and_analytics(client: TestClient):
    r = _post_csv(client, "valid.csv")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "records_loaded": 7, "students": 3}

    r = client.get("/students/more-than-3-twos")
    assert r.status_code == 200
    assert r.json() == [{"full_name": "Курочка Владимир", "count_twos": 5}]

    r = client.get("/students/less-than-5-twos")
    assert r.status_code == 200

    body = cast(list[dict[str, Any]], r.json())
    got = sorted(body, key=lambda d: str(d["full_name"]))

    expected = sorted(
        [
            {"full_name": "Москвичев Андрей", "count_twos": 0},
            {"full_name": "Глеб Александр", "count_twos": 1},
        ],
        key=lambda d: str(d["full_name"]),
    )
    assert got == expected


def test_upload_validation_error(client: TestClient):
    r = _post_csv(client, "invalid.csv")
    assert r.status_code == 400
    assert r.json() == {"status": "ROW_DATA_INVALID, line: 2", "records_loaded": 0, "students": 0}


def test_big_generated_csv(client: TestClient, tmp_path: Path) -> None:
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

    csv_data = file_path.read_bytes()
    r = client.post("/upload-grades", files={"file": ("grades.csv", csv_data, "text/csv")})
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "records_loaded": 50000, "students": 4}


def _read_file(name: str) -> str:
    return (Path(__file__).resolve().parent / "csv_data" / name).read_text(encoding="utf-8")


def _post_csv(client: TestClient, filename: str, *, upload_name: str = "grades.csv"):
    csv_data = _read_file(filename).encode("utf-8")
    return client.post("/upload-grades", files={"file": (upload_name, csv_data, "text/csv")})
