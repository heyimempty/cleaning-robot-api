from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException
from sqlmodel import Session

from src.cleaning_robot.config.dependencies import SessionDep
from src.cleaning_robot.services.robot_service import simulate_cleaning, get_current_map
from src.cleaning_robot.database.models.cleaning_session import CleaningSession
from src.cleaning_robot.schemas.action import Action
from src.cleaning_robot.schemas.start_location import StartLocation

router = APIRouter()


@router.post("/clean")
async def clean_endpoint(
    start: StartLocation,
    actions: list[Action],
    db: SessionDep,
):
    map_data = get_current_map(db)
    if not map_data or not isinstance(map_data, dict) or "grid" not in map_data:
        raise HTTPException(status_code=400, detail="No map set. Use /set-map first.")

    start_x, start_y = start.x, start.y
    if (
        not (0 <= start_x < map_data["cols"] and 0 <= start_y < map_data["rows"])
        or not map_data["grid"][start_y][start_x]
    ):
        raise HTTPException(status_code=400, detail="Invalid starting location.")

    try:
        cleaned_tiles, action_count = simulate_cleaning(
            start_x, start_y, actions, map_data
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    session = CleaningSession(
        start_time=datetime.now(timezone.utc),
        final_state="completed",
        num_actions=action_count,
        num_cleaned_tiles=len(cleaned_tiles),
        duration=0,
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    return {
        "cleaned_tiles": [{"x": x, "y": y} for x, y in cleaned_tiles],
        "final_state": "completed",
    }
