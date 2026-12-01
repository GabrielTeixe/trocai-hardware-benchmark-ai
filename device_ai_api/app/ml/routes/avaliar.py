from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas import InspecaoFisica, DispositivoManual, ResultadoAvaliacao, ResultadoDetector
from app.ml.classifier import classificador
from app.ml.detector import DetectorHardware
from app.database.models import Avaliacao

router = APIRouter(tags=["Avaliação"])

MAPA_TELA    = {"otima": 3, "boa": 2, "ruim": 1, "quebrada": 0}
MAPA_GERAL   = {"otima": 3, "boa": 2, "ruim": 1, "pessima": 0}
MAPA_BINARIO = {"sim": 1, "nao": 0}

@router.get(
    "/detectar",
    response_model=ResultadoDetector,
    summary="Detectar hardware automaticamente"
)
def detectar():
    detector = DetectorHardware()
    resultado = detector.detectar()
    return resultado.to_dict()

@router.post(
    "/avaliar/auto",
    response_model=ResultadoAvaliacao,
    summary="Avaliar com detecção automática"
)
def avaliar_auto(inspecao: InspecaoFisica, db: Session = Depends(get_db)):

    # Verificar modelo treinado
    if not classificador.modelo:
        raise HTTPException(status_code=503, detail="Modelo não treinado.")

    # Detectar hardware — tudo dentro da função
    hardware = DetectorHardware().detectar()

    # Verificar campos obrigatórios (exceto os que vêm da inspeção física)
    campos_faltando = [
        c for c in hardware.campos_pendentes
        if c not in ("tela_condicao", "condicao_geral", "idade_anos")
    ]
    if campos_faltando:
        raise HTTPException(
            status_code=422,
            detail=f"Não foi possível detectar automaticamente: {campos_faltando}. "
                   "Use /avaliar/manual."
        )

    idade = hardware.idade_anos if hardware.idade_anos is not None else 5.0

    dados = {
        "ram_gb":               hardware.ram_gb,
        "armazenamento_gb":     hardware.armazenamento_gb,
        "bateria_saude_pct":    hardware.bateria_saude_pct,
        "processador_geracao":  hardware.processador_geracao,
        "idade_anos":           idade,
        "placa_mae_ok":         MAPA_BINARIO[hardware.placa_mae_ok],
        "cooler_ok":            MAPA_BINARIO[hardware.cooler_ok],
        "teclado_ok":           MAPA_BINARIO[hardware.teclado_ok],
        "tela_condicao":        MAPA_TELA[inspecao.tela_condicao],
        "condicao_geral":       MAPA_GERAL[inspecao.condicao_geral],
    }

    resultado = classificador.predizer(dados)
    _persistir(db, inspecao.device_id, dados, resultado)
    return resultado

@router.post(
    "/avaliar/manual",
    response_model=ResultadoAvaliacao,
    summary="Avaliar com dados manuais (fallback)"
)
def avaliar_manual(dispositivo: DispositivoManual, db: Session = Depends(get_db)):
    if not classificador.modelo:
        raise HTTPException(status_code=503, detail="Modelo não treinado.")

    dados = dispositivo.codificar()
    resultado = classificador.predizer(dados)
    _persistir(db, dispositivo.device_id, dados, resultado)
    return resultado


# ── Interno

def _persistir(db: Session, device_id, dados: dict, resultado: dict):
    registro = Avaliacao(
        device_id        = device_id,
        classificacao    = resultado["classificacao"],
        score_parametros = resultado["score_parametros"],
        confianca        = resultado["confianca"],
        recomendacao     = resultado["recomendacao"],
        **dados
    )
    registro.set_shap({
        e["feature"]: e["contribuicao_shap"]
        for e in resultado["explicacao_shap"]
    })
    db.add(registro)
    db.commit()