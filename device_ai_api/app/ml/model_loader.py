import joblib
from app.core.config import MODEL_PATH
from app.core.logging import get_logger

logger = get_logger(__name__)


def salvar(payload: dict) -> None:

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(payload, MODEL_PATH)
    logger.info(f"Modelo salvo em {MODEL_PATH}")


def carregar() -> dict | None:

    if not MODEL_PATH.exists():
        logger.warning("Nenhum modelo salvo encontrado.")
        return None
    try:
        payload = joblib.load(MODEL_PATH)
        logger.info(f"Modelo carregado de {MODEL_PATH}")
        return payload
    except Exception as e:
        logger.error(f"Erro ao carregar modelo: {e}", exc_info=True)
        return None

def modelo_existe() -> bool:
    return MODEL_PATH.exists()