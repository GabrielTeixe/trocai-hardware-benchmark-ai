import pandas as pd
from sqlalchemy.orm import Session

from app.ml.pipeline import pipeline
from app.ml.dataset import FEATURES
from app.database.models import Avaliacao
from app.core.logging import get_logger

logger = get_logger(__name__)

#Controle de treino em andamento

_em_andamento = False

def esta_em_andamento() -> bool:
    return _em_andamento


def executar(db: Session, callback=None) -> dict:
    """
    Busca avaliações reais do banco, combina com dados sintéticos e treina.

    Args:
        db: sessão do banco de dados.
        callback: função opcional para progresso.

    Returns:
        dict com métricas do treinamento.
    """
    global _em_andamento
    if _em_andamento:
        raise RuntimeError("Treinamento já está em andamento.")

    _em_andamento = True
    try:
        dados_reais = _buscar_dados_reais(db)
        metricas = pipeline.treinar(dados_reais=dados_reais, callback=callback)
        logger.info(
            f"Treinamento concluído. "
            f"Acurácia teste: {metricas.get('acuracia_teste', 0)*100:.1f}%"
        )
        return metricas
    finally:
        _em_andamento = False


def _buscar_dados_reais(db: Session) -> pd.DataFrame | None:
    """Busca o histórico de avaliações do banco para enriquecer o treino."""
    registros = db.query(Avaliacao).all()
    if not registros:
        return None
    rows = []
    for r in registros:
        row = {f: getattr(r, f, 0) for f in FEATURES}
        row["label"] = r.classificacao
        rows.append(row)
    df = pd.DataFrame(rows)
    logger.info(f"{len(df)} avaliações reais carregadas do banco para o treino.")
    return df
