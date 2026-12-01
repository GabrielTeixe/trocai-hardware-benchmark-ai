from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database.connection import get_db
from app.database.models import Avaliacao
from app.database.schemas import avaliacaoHistorico

router = APIRouter(prefix="/historico", tags=["Historico"])

@router.get("/", response_model=list[avaliacaoHistorico], summary="Listar avaliações")
def listar(
    limite: int = Query(50, ge=1, le=500),
    classificacao: str | None = Query(None, description="revenda | lixo_eletronico"),
    db: Session = Depends(get_db)
):
    query = db.query(Avaliacao).order_by(Avaliacao.criado_em.desc())
    if classificacao:
        query = query.filter(Avaliacao.classificacao == classificacao)
    return query.limit(limite).all()

@router.get("/stats", summary="Estatísticas do Histórico")
def stats(db: Session = Depends(get_db)):
    total = db.query(Avaliacao).count()
    revenda = db.query(Avaliacao).filter(Avaliacao.classificacao == "revenda").count()
    lixo = total - revenda
    media_score = db.query(func.avg(Avaliacao.score_parametros)).scalar() or 0
    return {
        "total": total,
        "revenda": revenda,
        "lixo_eletronico": lixo,
        "pct_revenda": round(revenda / total *100,1) if total else 0,
        "score_medio": round(float(media_score), 1),
    }

@router.get("/{id}", summary="Detalhes de uma avaliação")
def detalhe(id: int, db: Session = Depends(get_db)):
    registro = db.query(Avaliacao).filter(Avaliacao.id == id).first()
    if not registro:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Avaliação não encontrada.")
    return {
        **avaliacaoHistorico.model_validate(registro).model_dump(),
        "shap_values": registro.get_shap()
    }