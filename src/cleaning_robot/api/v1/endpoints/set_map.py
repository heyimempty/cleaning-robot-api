from fastapi import APIRouter, UploadFile, HTTPException
from src.cleaning_robot.config.dependencies import SessionDep
from src.cleaning_robot.services.robot_service import parse_map

router = APIRouter()


@router.post("/set-map")
async def set_map(file: UploadFile, db: SessionDep):
    try:
        content = await file.read()
        file_type = file.filename.split(".")[-1].lower()
        map_data = parse_map(content, file_type, db)
        return {
            "message": "Map set successfully",
            "rows": map_data["rows"],
            "cols": map_data["cols"],
            "map_id": map_data.get("_map_id"),
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
