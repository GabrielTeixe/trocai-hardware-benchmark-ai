from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database.models import Avaliacao
from app.core.parameters import carregar
from app.core.logging import get_logger

logger = get_logger(__name__)

def gerar_relatorio_avaliacao(avaliacao_id: int, db: Session) -> dict:
    """
    Gera relatório completo de uma avaliação específica.
    Inclui os dados do hardware, resultado, SHAP e recomendação.
    """
    registro = db.query(Avaliacao).filter(Avaliacao.id == avaliacao_id).first()
    if not registro:
        raise ValueError(f"Avaliação #{avaliacao_id} não encontrada")

    params = carregar()
    componentes = params["componentes"]

    hardware = {}
    features = [
        "ram_gb", "armazenamento_gb", "bateria_saude_pct", "tela_condicao",
        "placa_mae_ok", "processador_geracao", "cooler_ok", "teclado_ok",
        "condicao_geral", "idade_anos"
    ]
    for feat in features:
        valor = getattr(registro, feat, None)
        config = componentes.get(feat, {})
        hardware[feat] = {
            "descricao": config.get("descricao", feat),
            "valor": valor,
            "unidade": config.get("unidade",""),
        }

    return {
        "id":               registro.id,
        "device_id":        registro.device_id,
        "data_avaliacao":   registro.criado_em.isoformat(),
        "classificacao":    registro.classificacao,
        "score_parametros": registro.score_parametros,
        "confianca":        registro.confianca,
        "recomendacao":     registro.recomendacao,
        "hardware":         hardware,
        "shap_values":      registro.get_shap(),
        "gerado_em":        datetime.utcnow().isoformat(),
    }

def gerar_relatorio_geral(db: Session) -> dict:

    total = db.query(Avaliacao).count()
    revenda = db.query(Avaliacao).filter(Avaliacao.classificacao == "revenda").count()
    lixo = total - revenda

    score_medio  = db.query(func.avg(Avaliacao.score_parametros)).scalar() or 0
    conf_media   = db.query(func.avg(Avaliacao.confianca)).scalar() or 0
    score_max    = db.query(func.max(Avaliacao.score_parametros)).scalar() or 0
    score_min    = db.query(func.min(Avaliacao.score_parametros)).scalar() or 0

    # Últimas 5 avaliações
    recentes = (
        db.query(Avaliacao)
        .order_by(Avaliacao.criado_em.desc())
        .limit(5)
        .all()
    )

    return {
        "total_avaliacoes":  total,
        "revenda":           revenda,
        "lixo_eletronico":   lixo,
        "pct_revenda":       round(revenda / total * 100, 1) if total else 0,
        "score_medio":       round(float(score_medio), 1),
        "score_max":         round(float(score_max), 1),
        "score_min":         round(float(score_min), 1),
        "confianca_media":   round(float(conf_media), 4),
        "recentes": [
            {
                "id":            r.id,
                "device_id":     r.device_id,
                "classificacao": r.classificacao,
                "score":         r.score_parametros,
                "data":          r.criado_em.isoformat(),
            }
            for r in recentes
        ],
        "gerado_em": datetime.utcnow().isoformat(),
    }
