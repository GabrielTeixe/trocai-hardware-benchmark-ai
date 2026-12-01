"""""
Responde à pergunta: "Por que o modelo tomou essa decisão?"
Mostra o quanto cada feature contribuiu para o resultado,
com valores positivos puxando para revenda e negativos para descarte.
"""

import pandas as pd
from app.ml.dataset import FEATURES
from app.core.parameters import carregar
from app.core.logging import get_logger

logger = get_logger(__name__)


def calcular_shap(modelo_clf, dados: dict) -> list[dict]:

    if modelo_clf is None:
        return []

    try:
        import shap

        X = pd.DataFrame([{f: dados.get(f, 0) for f in FEATURES}])
        explainer = shap.TreeExplainer(modelo_clf)
        values = explainer.shap_values(X)

        params = carregar()
        componentes = params["componentes"]

        resultado = []
        for feat, val in zip(FEATURES, values[0]):
            resultado.append({
                "feature":           feat,
                "descricao":         componentes.get(feat, {}).get("descricao", feat),
                "contribuicao_shap": round(float(val), 4)
            })

        # Ordenar por maior impacto absoluto
        resultado.sort(key=lambda x: abs(x["contribuicao_shap"]), reverse=True)
        return resultado

    except ImportError:
        logger.warning("SHAP não instalado. Instale com: pip install shap")
        return []
    except Exception as e:
        logger.error(f"Erro ao calcular SHAP: {e}", exc_info=True)
        return []


def resumo_shap(shap_values: list[dict], top_n: int = 3) -> str:
    """
    Gera um texto explicativo em linguagem simples com os top N fatores.

    Exemplo de saída:
        "Os principais fatores foram: Placa-mãe funcional (+0.35),
         Saúde da bateria (+0.12), Idade do aparelho (-0.08)."
    """
    if not shap_values:
        return "Explicação não disponível."

    top = shap_values[:top_n]
    partes = []
    for item in top:
        sinal = "+" if item["contribuicao_shap"] >= 0 else ""
        partes.append(f"{item['descricao']} ({sinal}{item['contribuicao_shap']:.2f})")

    return f"Principais fatores: {', '.join(partes)}."