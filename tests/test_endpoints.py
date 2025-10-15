from __future__ import annotations

import io
from fastapi.testclient import TestClient

from src.cleaning_robot.main import app

client = TestClient(app)


def test_set_map_txt():
    with open("tests/test_files/map.txt", "rb") as f:
        response = client.post(
            "/api/v1/set-map", files={"file": ("map.txt", f, "text/plain")}
        )
    assert response.status_code == 200
    assert response.json() == {
        "message": "Map set successfully",
        "rows": 5,
        "cols": 15,
        "map_id": 1,
    }


def test_set_map_json():
    with open("tests/test_files/map.json", "rb") as f:
        response = client.post(
            "/api/v1/set-map", files={"file": ("map.json", f, "application/json")}
        )
    assert response.status_code == 200
    assert response.json() == {
        "message": "Map set successfully",
        "rows": 5,
        "cols": 15,
        "map_id": 2,
    }


def test_set_map_unsupported_type():
    fake_csv = io.BytesIO(b"x; y; walkable\n1;2;true\n")
    response = client.post(
        "/api/v1/set-map", files={"file": ("map.csv", fake_csv, "text/csv")}
    )
    assert response.status_code == 400
    assert "Unsupported file type" in response.json()["detail"]


def test_set_map_txt_inconsistent_rows():
    bad_txt = io.BytesIO(b"oxoxo\noxo\noxoxo\n")
    response = client.post(
        "/api/v1/set-map", files={"file": ("bad.txt", bad_txt, "text/plain")}
    )
    assert response.status_code == 400
    assert "Invalid TXT format" in response.json()["detail"]


def test_set_map_json_missing_keys():
    bad_json = io.BytesIO(b'{"rows": 5, "cols": 5}')
    response = client.post(
        "/api/v1/set-map", files={"file": ("bad.json", bad_json, "application/json")}
    )
    assert response.status_code == 400
    assert "Invalid JSON format" in response.json()["detail"]


def test_clean_success():
    with open("tests/test_files/map.txt", "rb") as f:
        client.post("/api/v1/set-map", files={"file": ("map.txt", f, "text/plain")})
    data = {"start": {"x": 5, "y": 0}, "actions": [{"direction": "east", "steps": 2}]}
    response = client.post("/api/v1/clean?model=base", json=data)
    assert response.status_code in (200, 201)
    result = response.json()
    assert result["final_state"] == "completed"
    assert {"x": 5, "y": 0} in result["cleaned_tiles"]
    assert {"x": 6, "y": 0} in result["cleaned_tiles"]
    assert {"x": 7, "y": 0} in result["cleaned_tiles"]
    assert len(result["cleaned_tiles"]) == 3


def test_clean_invalid_start():
    with open("tests/test_files/map.txt", "rb") as f:
        client.post("/api/v1/set-map", files={"file": ("map.txt", f, "text/plain")})
    data = {"start": {"x": 20, "y": 0}, "actions": [{"direction": "east", "steps": 2}]}
    response = client.post("/api/v1/clean?model=base", json=data)
    assert response.status_code == 400
    assert "Invalid starting location" in response.json()["detail"]


def test_clean_invalid_direction():
    with open("tests/test_files/map.txt", "rb") as f:
        client.post("/api/v1/set-map", files={"file": ("map.txt", f, "text/plain")})
    data = {
        "start": {"x": 5, "y": 0},
        "actions": [{"direction": "northeast", "steps": 1}],
    }
    response = client.post("/api/v1/clean?model=base", json=data)
    assert response.status_code == 400
    assert "Invalid direction" in response.json()["detail"]


def test_clean_collision_detected():
    with open("tests/test_files/map.txt", "rb") as f:
        client.post("/api/v1/set-map", files={"file": ("map.txt", f, "text/plain")})
    data = {
        "start": {"x": 5, "y": 0},
        "actions": [{"direction": "east", "steps": 50}],
    }
    response = client.post("/api/v1/clean?model=base", json=data)
    assert response.status_code == 400
    assert "Collision detected" in response.json()["detail"]


def test_clean_premium_ignores_previously_clean():
    with open("tests/test_files/map.txt", "rb") as f:
        client.post("/api/v1/set-map", files={"file": ("map.txt", f, "text/plain")})

    body = {
        "start": {"x": 5, "y": 0},
        "actions": [{"direction": "east", "steps": 2}],
        "previously_clean": [{"x": 5, "y": 0}, {"x": 6, "y": 0}],
    }

    r_base = client.post("/api/v1/clean?model=base", json=body)
    assert r_base.status_code in (200, 201)
    tiles_base = {(t["x"], t["y"]) for t in r_base.json()["cleaned_tiles"]}

    r_prem = client.post("/api/v1/clean?model=premium", json=body)
    assert r_prem.status_code in (200, 201)
    tiles_prem = {(t["x"], t["y"]) for t in r_prem.json()["cleaned_tiles"]}

    assert (5, 0) in tiles_base and (6, 0) in tiles_base and (7, 0) in tiles_base
    assert (
        (5, 0) not in tiles_prem and (6, 0) not in tiles_prem and (7, 0) in tiles_prem
    )
    assert len(tiles_base) == 3
    assert len(tiles_prem) == 1


def test_history_returns_csv_after_clean():
    with open("tests/test_files/map.txt", "rb") as f:
        client.post("/api/v1/set-map", files={"file": ("map.txt", f, "text/plain")})
    data = {"start": {"x": 5, "y": 0}, "actions": [{"direction": "east", "steps": 1}]}
    client.post("/api/v1/clean?model=base", json=data)

    response = client.get("/api/v1/history")
    assert response.status_code == 200
    assert response.headers.get("content-type", "").startswith("text/csv")
    text = response.text
    assert "id,start_time,final_state,num_actions,num_cleaned_tiles,duration" in text
    assert text.count("\n") >= 2
