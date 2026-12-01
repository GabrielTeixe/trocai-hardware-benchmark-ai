from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from app.core.config import DATABASE_URL
from app.core.logging import get_logger

logger = get_logger(__name__)

#ENGINE

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # necessário para SQLite + FastAPI
    echo=False  # True para logar todas as queries SQL
)

# Habilita suporte a chaves estrangeiras no SQLite (desativado por padrão)
@event.listens_for(engine, "connect")
def _ativar_fk(dbapi_con, _):
    dbapi_con.execute("PRAGMA foreign_keys=ON")


#SESSÃO

SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

#BASE ORM

class Base(DeclarativeBase):
    pass

# DEPENDENCIA FastAPI
def get_db():

    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

# INICIALIZAÇÃO

def criar_tabelas():
    """
    Cria todas as tabelas definidas nos models ORM se ainda não existirem.
    Chamado no startup da aplicação (main.py).
    """
    from app.database.models import Avaliacao  # evita import circular
    Base.metadata.create_all(bind=engine)
    logger.info("Tabelas do banco verificadas/criadas com sucesso.")
