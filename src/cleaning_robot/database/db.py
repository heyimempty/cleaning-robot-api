from sqlmodel import SQLModel, Session, create_engine
from src.cleaning_robot.config.settings import settings

sqlite_url = settings.db_url

connect_args = {"check_same_thread": False}
settings.ensure_db_dir_exists()
engine = create_engine(sqlite_url, connect_args=connect_args)


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session
