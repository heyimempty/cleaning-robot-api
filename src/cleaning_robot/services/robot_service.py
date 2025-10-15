from __future__ import annotations

import json
from typing import Dict, Iterable, Set, Tuple, Optional

from sqlmodel import Session

from src.cleaning_robot.database.crud.map import MapCRUD


def _parse_txt(content_str: str) -> Dict:
    lines = [line.strip() for line in content_str.splitlines() if line.strip()]
    if not lines or not all(len(line) == len(lines[0]) for line in lines):
        raise ValueError("Invalid TXT format: inconsistent row lengths or empty.")
    if not all(char in "ox" for line in lines for char in line):
        raise ValueError("TXT must contain only 'o' and 'x'.")
    grid = [[char == "o" for char in line] for line in lines]
    return {"grid": grid, "rows": len(lines), "cols": len(lines[0]) if lines else 0}


def _parse_json(content_str: str) -> Dict:
    data = json.loads(content_str)
    if not all(k in data for k in ("rows", "cols", "tiles")):
        raise ValueError("Invalid JSON format: expected keys 'rows', 'cols', 'tiles'.")
    rows, cols = data["rows"], data["cols"]
    grid = [[False] * cols for _ in range(rows)]
    for tile in data["tiles"]:
        x, y = tile.get("x"), tile.get("y")
        if (
            isinstance(x, int)
            and isinstance(y, int)
            and 0 <= x < cols
            and 0 <= y < rows
        ):
            grid[y][x] = bool(tile.get("walkable", False))
    return {"grid": grid, "rows": rows, "cols": cols}


def parse_map_content(file_content: bytes, file_type: str) -> Dict:
    if not file_type:
        raise ValueError("Unsupported file type. Use .txt or .json.")
    try:
        content_str = file_content.decode("utf-8")
    except UnicodeDecodeError as e:
        raise ValueError("File must be UTF-8 encoded.") from e

    if file_type == "txt":
        return _parse_txt(content_str)
    if file_type == "json":
        return _parse_json(content_str)
    raise ValueError("Unsupported file type. Use .txt or .json.")


def serialize_map(map_data: Dict) -> bytes:
    return json.dumps(map_data).encode("utf-8")


def get_current_map(db: Session) -> Optional[Dict]:
    maps_crud = MapCRUD()
    latest = maps_crud.get_latest(db)
    if not latest:
        return None
    return json.loads(latest.data.decode("utf-8"))


def simulate_cleaning(
    start_x: int,
    start_y: int,
    actions: list,
    map_data: Dict,
    *,
    premium: bool = False,
    previously_clean: Iterable[tuple[int, int]] | None = None,
) -> Tuple[Set[Tuple[int, int]], int]:
    prev = set(previously_clean or [])
    cleaned_tiles: Set[Tuple[int, int]] = set()
    current_x, current_y = start_x, start_y
    action_count = 0

    def validate(nx: int, ny: int):
        if not (0 <= nx < map_data["cols"] and 0 <= ny < map_data["rows"]):
            raise ValueError("Collision detected")
        if not map_data["grid"][ny][nx]:
            raise ValueError("Collision detected")

    validate(current_x, current_y)
    if not (premium and (current_x, current_y) in prev):
        cleaned_tiles.add((current_x, current_y))

    for action in actions:
        direction = action.direction.lower()
        steps = int(action.steps)
        if direction not in {"north", "east", "south", "west"}:
            raise ValueError("Invalid direction")
        dx, dy = {"north": (0, -1), "east": (1, 0), "south": (0, 1), "west": (-1, 0)}[
            direction
        ]

        for _ in range(steps):
            action_count += 1
            nx, ny = current_x + dx, current_y + dy
            validate(nx, ny)
            current_x, current_y = nx, ny
            if premium and (nx, ny) in prev:
                continue
            cleaned_tiles.add((current_x, current_y))

    return cleaned_tiles, action_count
