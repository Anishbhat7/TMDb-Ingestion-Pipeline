from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from config import DB_NAME
from db.schema import Base


engine = create_engine(f"sqlite:///{DB_NAME}")

SessionLocal = sessionmaker(bind=engine)


def create_database():
    Base.metadata.create_all(engine)