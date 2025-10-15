# src/cleaning_robot/api/v1/router.py
from fastapi import APIRouter
from src.cleaning_robot.api.v1.endpoints.set_map import router as map_router
from src.cleaning_robot.api.v1.endpoints.clean import router as clean_router
from src.cleaning_robot.api.v1.endpoints.history import router as history_router

api_router = APIRouter()
api_router.include_router(map_router)
api_router.include_router(clean_router)
api_router.include_router(history_router)
