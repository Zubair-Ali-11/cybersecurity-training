"""Database connection setup."""
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# SQLite = a SQL database stored in one local file, no server to install.
# To move to PostgreSQL/MySQL later, change this URL (and remove connect_args).
DATABASE_URL = "sqlite:///./bank.db"

# check_same_thread=False: FastAPI may use the connection from different threads.
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# A "session" is one conversation with the database.
SessionLocal = sessionmaker(bind=engine)


# All table classes inherit from this.
class Base(DeclarativeBase):
    pass


def get_db():
    """Give each request its own session and always close it afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
