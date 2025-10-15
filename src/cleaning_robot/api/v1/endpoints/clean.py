from __future__ import annotations

from datetime import datetime, timezone
from time import perf_counter
from typing import Literal

from fastapi import APIRouter, HTTPException, Query

from src.cleaning_robot.config.dependencies import SessionDep
from src.cleaning_robot.database.crud.cleaning_session import cleaning_sessions
from src.cleaning_robot.schemas.clean_request import CleanModel, CleanRequest
from src.cleaning_robot.services.robot_service import get_current_map, simulate_cleaning

router = APIRouter()


@router.post("/clean", status_code=201)
async def clean_endpoint(
    body: CleanRequest,
    db: SessionDep,
    model: CleanModel = Query(..., description="Select the robot model."),
):
    map_data = get_current_map(db)
    if not map_data or "grid" not in map_data:
        raise HTTPException(status_code=400, detail="No map set. Use /set-map first.")

    start_x, start_y = body.start.x, body.start.y
    if (
        not (0 <= start_x < map_data["cols"] and 0 <= start_y < map_data["rows"])
        or not map_data["grid"][start_y][start_x]
    ):
        raise HTTPException(status_code=400, detail="Invalid starting location.")

    prev = {(t.x, t.y) for t in (body.previously_clean or [])}

    t0 = perf_counter()
    try:
        cleaned_tiles, action_count = simulate_cleaning(
            start_x,
            start_y,
            body.actions,
            map_data,
            premium=(model == CleanModel.premium),
            previously_clean=prev,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    created = cleaning_sessions.create(
        db,
        {
            "start_time": datetime.now(timezone.utc),
            "final_state": "completed",
            "num_actions": action_count,
            "num_cleaned_tiles": len(cleaned_tiles),
            "duration": int(perf_counter() - t0),
        },
    )

    return {
        "session_id": created.id,
        "model": model,
        "cleaned_tiles": [{"x": x, "y": y} for x, y in sorted(cleaned_tiles)],
        "final_state": created.final_state,
    }
