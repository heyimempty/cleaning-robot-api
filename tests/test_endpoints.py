from fastapi.testclient import TestClient
from cleaning_robot.main import app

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


# def test_set_map_json():
#     with open("tests/test_files/map.json", "rb") as f:
#         response = client.post(
#             "/api/v1/set-map", files={"file": ("map.json", f, "application/json")}
#         )
#     assert response.status_code == 200
#     assert response.json() == {"message": "Map set successfully", "rows": 5, "cols": 15}


# def test_clean_success():
#     with open("tests/test_files/map.txt", "rb") as f:
#         client.post("/api/v1/set-map", files={"file": ("map.txt", f, "text/plain")})
#     data = {"start": {"x": 5, "y": 0}, "actions": [{"direction": "east", "steps": 2}]}
#     response = client.post("/api/v1/clean", json=data)
#     assert response.status_code == 200
#     result = response.json()
#     assert result["final_state"] == "completed"
#     assert len(result["cleaned_tiles"]) == 3
#     assert {"x": 5, "y": 0} in result["cleaned_tiles"]
#     assert {"x": 6, "y": 0} in result["cleaned_tiles"]
#     assert {"x": 7, "y": 0} in result["cleaned_tiles"]


# def test_clean_invalid_start():
#     with open("tests/test_files/map.txt", "rb") as f:
#         client.post("/api/v1/set-map", files={"file": ("map.txt", f, "text/plain")})
#     data = {"start": {"x": 20, "y": 0}, "actions": [{"direction": "east", "steps": 2}]}
#     response = client.post("/api/v1/clean", json=data)
#     assert response.status_code == 400
#     assert "Invalid starting location" in response.json()["detail"]


# def test_clean_no_map():
#     data = {"start": {"x": 0, "y": 0}, "actions": [{"direction": "east", "steps": 1}]}
#     response = client.post("/api/v1/clean", json=data)
#     assert response.status_code == 400
#     assert "No map set" in response.json()["detail"]
