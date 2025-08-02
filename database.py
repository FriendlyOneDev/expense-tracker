from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv
import os

load_dotenv()
PRODUCTION = os.environ.get("PRODUCTION", "False")

if PRODUCTION == "False":
    DATABASE_URL = "sqlite:///test.db"
else:
    DATABASE_URL = os.environ.get("DATABASE_URL")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


def init_db():
    import models

    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    init_db()
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    print("Tables in DB:", tables)
