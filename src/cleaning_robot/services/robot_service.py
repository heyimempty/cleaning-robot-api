# src/cleaning_robot/services/robot_service.py
from __future__ import annotations

import json
from typing import Dict, Set, Tuple, Optional

from sqlmodel import Session, select

from src.cleaning_robot.database.models.map import Map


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


def parse_map(file_content: bytes, file_type: str, db: Session) -> Dict:
    """
    Lê o ficheiro (txt/json), valida e CONVERTE p/ estrutura interna,
    depois persiste na BD (tabela maps) e devolve o dicionário.
    """
    try:
        content_str = file_content.decode("utf-8")
        if file_type == "txt":
            map_data = _parse_txt(content_str)
        elif file_type == "json":
            map_data = _parse_json(content_str)
        else:
            raise ValueError("Unsupported file type. Use .txt or .json.")

        # Persistir na BD
        serialized = json.dumps(map_data).encode("utf-8")
        db_map = Map(data=serialized, rows=map_data["rows"], cols=map_data["cols"])
        db.add(db_map)
        db.commit()
        db.refresh(db_map)

        # (opcional) incluir o id do mapa na resposta
        map_data["_map_id"] = db_map.id
        return map_data

    except Exception as e:
        # Em caso de erro, tentar rollback (caso tenha havido add)
        try:
            db.rollback()
        except Exception:
            pass
        raise ValueError(f"Failed to parse map: {e}") from e


def get_current_map(db: Session) -> Optional[Dict]:
    """
    Vai buscar o mapa mais recente.
    """
    # select + order_by (SQLModel)
    stmt = select(Map).order_by(Map.id.desc())
    latest_map = db.exec(stmt).first()
    if not latest_map:
        return None
    return json.loads(latest_map.data.decode("utf-8"))


def simulate_cleaning(
    start_x: int, start_y: int, actions: list, map_data: Dict
) -> Tuple[Set[Tuple[int, int]], int]:
    cleaned_tiles: Set[Tuple[int, int]] = {(start_x, start_y)}
    current_x, current_y = start_x, start_y
    action_count = 0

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
            if not (0 <= nx < map_data["cols"] and 0 <= ny < map_data["rows"]):
                raise ValueError("Collision detected")
            if not map_data["grid"][ny][nx]:
                raise ValueError("Collision detected")
            current_x, current_y = nx, ny
            cleaned_tiles.add((current_x, current_y))

    return cleaned_tiles, action_count
