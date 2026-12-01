import logging
import sys
from logging.handlers import RotatingFileHandler
from app.core.config import LOGS_DIR

#FORMATO

FORMATO = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
DATA_FMT = "%Y-%m-%d %H:%M:%S"

#HANDLERS

def _criar_console_handler() ->logging.StreamHandler:
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(logging.DEBUG)
    handler.setFormatter(logging.Formatter(FORMATO, datefmt=DATA_FMT))
    return handler

def _criar_file_handler() ->RotatingFileHandler:
    handler = RotatingFileHandler(
        filename= LOGS_DIR / "app.log",
        maxBytes= 5* 1024 * 1024,
        backupCount= 3,
        encoding= "utf-8"
    )
    handler.setLevel(logging.INFO)
    handler.setFormatter(logging.Formatter(FORMATO, datefmt=DATA_FMT))
    return handler

#CONFIGURAÇÃO RAIZ

def configurar_logging(nivel: int = logging.DEBUG):

    logger_raiz = logging.getLogger()
    logger_raiz.setLevel(nivel)

    # Evita duplicar handlers se chamado mais de uma vez
    if not logger_raiz.handlers:
        logger_raiz.addHandler(_criar_console_handler())
        logger_raiz.addHandler(_criar_file_handler())

    for lib in ("uvicorn.access", "sqlalchemy.engine", "httpx", "mlflow"):
        logging.getLogger(lib).setLevel(logging.WARNING)

def get_logger(nome: str) -> logging.Logger:
    return logging.getLogger(nome)