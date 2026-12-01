""""
Serviço de previsão — combina detecção de hardware com inspeção física
e delega a classificação ao pipeline de ML.
"""

from sqlalchemy.orm import Session

from app.ml.pipeline import Pipeline
from app.ml.detector import DetectorHardware
from app.ml.feature_engineering import MAPA_TELA, MAPA_GERAL, MAPA_BINARIO
from app.database.models import Avaliacao
from app.core.logging import get_logger

logger = get_logger(__name__)


def classificar_auto(tela_condicao: str, condicao_geral: str,
                     device_id: str | None, db: Session) -> dict:

    if not Pipeline.modelo.treinado:
        raise RuntimeError("Modelo não treinado. Chame o serviço de treinamento primeiro.")

    # DETECÇÃO AUTOMATICA DO HARDWARE
    hardware = DetectorHardware().detectar()

    # VERIFICA SE CAMPOS OBRIGATORIOS FORAM DETECTADOS
    campos_faltando = [
        c for c in hardware.campos_pendentes
        if c not in ("tela_condicao", "condicao_geral")
    ]
    if campos_faltando:
        raise ValueError(
            f"Hardware não detectado automaticamente: {campos_faltando}. "
            "Use classificar_manual() informando todos os dados."
        )

    dados = {
        "ram_gb":               hardware.ram_gb,
        "armazenamento_gb":     hardware.armazenamento_gb,
        "bateria_saude_pct":    hardware.bateria_saude_pct,
        "processador_geracao":  hardware.processador_geracao,
        "idade_anos":           hardware.idade_anos,
        "placa_mae_ok":         MAPA_BINARIO[hardware.placa_mae_ok],
        "cooler_ok":            MAPA_BINARIO[hardware.cooler_ok],
        "teclado_ok":           MAPA_BINARIO[hardware.teclado_ok],
        "tela_condicao":        MAPA_TELA[tela_condicao],
        "condicao_geral":       MAPA_GERAL[condicao_geral],
    }

    resultado = Pipeline.predizer(dados)
    _salvar(db, device_id, dados, resultado)
    logger.info(f"Dispositivo '{device_id}' → {resultado['classificacao']} "
                f"(score={resultado['score_parametros']})")
    return resultado


def classificar_manual(dados_codificados: dict, device_id: str | None,
                       db: Session) -> dict:

    if not Pipeline.modelo.treinado:
        raise RuntimeError("Modelo não treinado")

    resultado = Pipeline.predizer(dados_codificados)
    _salvar(db, device_id, dados_codificados, resultado)
    logger.info(f"Dispositivo '{device_id}' (manual) -> {resultado['classificacao']}")
    return resultado

def _salvar(db: Session, device_id, dados: dict, resultado: dict):

    registro = Avaliacao(
        device_id = device_id,
        classificacao = resultado["classificacao"],
        score_parametros = resultado["score_parametros"],
        confianca = resultado["confianca"],
        recomendacao = resultado["recomendacao"],
        **dados
    )
    shap_dict = {}
    for item in resultado.get("explicacao_shap", []):
        if isinstance(item, dict):
            shap_dict[item.get("feature","")] = item.get("contribuicao_shap",0)
    registro.set_shap(shap_dict)
    db.add(registro)
    db.commit()