from fastapi import Security, HTTPException, status
from fastapi.security import APIKeyHeader
from app.core.config import API_KEY
from app.core.logging import get_logger

logger = get_logger(__name__)

_api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

async def verificar_api_key(chave: str = Security(_api_key_header)) -> str | None:
    """
    Dependência do FastAPI para proteger endpoints.

    - Se API_KEY não estiver configurada → libera acesso (modo dev)
    - Se API_KEY estiver configurada → valida o header X-API-Key
    """
    # Modo desenvolvimento: sem autenticação
    if not API_KEY:
        return None

    if chave != API_KEY:
        logger.warning(f"Tentativa de acesso com API Key inválida: '{chave}'")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API Key inválida ou ausente. Envie o header X-API-Key."
        )

    return chave