from fastapi import APIRouter
from src.cleaning_robot.api.v1.endpoints.set_map import router as set_map_router
from src.cleaning_robot.api.v1.endpoints.clean import router as clean_router

# from src.cleaning_robot.api.v1.endpoints.maps import router as maps_router


# Initialize the API router with a versioned prefix
api_router = APIRouter()

# Include the set-map endpoint router
api_router.include_router(set_map_router)
api_router.include_router(clean_router)

# api_router.include_router(maps_router)
# api_router.include_router(history_router)
