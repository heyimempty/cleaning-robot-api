from contextlib import asynccontextmanager
from fastapi import FastAPI
from src.cleaning_robot.database.db import create_db_and_tables
from src.cleaning_robot.api.v1.router import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(api_router, prefix="/api/v1")
