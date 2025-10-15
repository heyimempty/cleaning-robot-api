from __future__ import annotations

from fastapi import APIRouter, UploadFile, HTTPException

from src.cleaning_robot.config.dependencies import SessionDep
from src.cleaning_robot.database.crud.map import maps
from src.cleaning_robot.services.robot_service import parse_map_content, serialize_map

router = APIRouter()


@router.post("/set-map")
async def set_map(file: UploadFile, db: SessionDep):
    try:
        content = await file.read()
        filename = file.filename or ""
        file_type = filename.split(".")[-1].lower() if "." in filename else ""
        map_data = parse_map_content(content, file_type)

        serialized = serialize_map(map_data)
        created = maps.create(
            db,
            {
                "data": serialized,
                "rows": map_data["rows"],
                "cols": map_data["cols"],
            },
        )

        return {
            "message": "Map set successfully",
            "rows": created.rows,
            "cols": created.cols,
            "map_id": created.id,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
