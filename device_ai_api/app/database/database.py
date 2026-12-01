import os
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DB_PATH = os.path.join(os.path.dirname(__file__),"..", "data", "dispositivos.db")
os.makedirs(os.path.dirname(DB_PATH),exist_ok=True)

engine = create_engine(
    f"sqlite:///{DB_PATH}",
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(bind=engine, autocommit = False, autoflush=False)

class Base(DeclarativeBase):
    pass

def get_db():

    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def criar_tabelas():
    from app.database.models import Avaliacao
    Base.metadata.create_all(bind=engine)