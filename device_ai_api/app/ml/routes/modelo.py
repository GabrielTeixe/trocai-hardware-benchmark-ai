import pandas as pd
from fastapi import APIRouter, BackgroundTasks, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas import StatusModelo
from app.ml.pipeline import pipeline
from app.database.models import Avaliacao
from app.ml.dataset import FEATURES

router = APIRouter(prefix="/modelo", tags=["Modelo ML"])

_treino_em_andamento = False


@router.post("/treinar", summary="Treinar ou re-treinar o modelo")
def treinar(background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    global _treino_em_andamento
    if _treino_em_andamento:
        return {"mensagem": "Treinamento já está em andamento."}

    registros = db.query(Avaliacao).all()
    dados_reais = None
    if registros:
        rows = []
        for r in registros:
            row = {f: getattr(r, f, 0) for f in FEATURES}
            row["label"] = r.classificacao
            rows.append(row)
        dados_reais = pd.DataFrame(rows)

    def executar():
        global _treino_em_andamento
        _treino_em_andamento = True
        try:
            pipeline.treinar(
                dados_reais=dados_reais,
                callback=lambda msg: print(f"[TREINO] {msg}")
            )
        finally:
            _treino_em_andamento = False

    background_tasks.add_task(executar)
    return {
        "mensagem": "Treinamento iniciado em background.",
        "amostras_reais": len(dados_reais) if dados_reais is not None else 0
    }


@router.get("/status", summary="Status do modelo")
def status(db: Session = Depends(get_db)):
    total = db.query(Avaliacao).count()
    s = pipeline.status()
    return {
        "treinado":             s["treinado"],
        "acuracia_treino":      s["acuracia_treino"],
        "acuracia_teste":       s["acuracia_teste"],
        "total_amostras":       total,
        "importancia_features": s["importancia_features"],
        "mlflow_run_id":        s["mlflow_run_id"],
    }


@router.get("/em-andamento", summary="Verifica se há treinamento em curso")
def em_andamento():
    return {"em_andamento": _treino_em_andamento}