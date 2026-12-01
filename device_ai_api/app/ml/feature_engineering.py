import pandas as pd
import numpy as np
from app.ml.dataset import FEATURES
from app.core.parameters import carregar
from app.core.logging import get_logger

logger = get_logger(__name__)

# Mapeamentos de string → inteiro
MAPA_TELA    = {"otima": 3, "boa": 2, "ruim": 1, "quebrada": 0}
MAPA_GERAL   = {"otima": 3, "boa": 2, "ruim": 1, "pessima": 0}
MAPA_BINARIO = {"sim": 1, "nao": 0}

class FeatureEngine:
    """
    Transforma dados brutos (strings + números) em features numéricas.
    Também calcula o score de parâmetros baseado na memória da IA.
    """

    def codificar(self, dados_brutos: dict) -> tuple[dict, list[str]]:
        params = carregar()
        componentes = params["componentes"]
        codificados = {}
        erros = []

        for nome, config in componentes.items():
            if nome not in dados_brutos:
                erros.append(f"Campo ausente: '{nome}' ({config.get('descricao', nome)})")
                continue

            valor = dados_brutos[nome]
            tipo  = config.get("tipo", "numerico")

            try:
                if tipo == "numerico":
                    codificados[nome] = float(str(valor).replace(",", "."))
                elif tipo in ("categorico", "binario"):
                    opcoes = config.get("opcoes", {})
                    if isinstance(valor, str):
                        if valor not in opcoes:
                            erros.append(
                                f"Valor inválido para '{nome}': '{valor}'. "
                                f"Opções: {list(opcoes.keys())}"
                            )
                            continue
                        codificados[nome] = opcoes[valor]
                    else:
                        codificados[nome] = int(valor)
            except (ValueError, TypeError) as e:
                erros.append(f"Erro ao converter '{nome}': {e}")

        return codificados, erros

    def para_dataframe(self, dados: dict) -> pd.DataFrame:
        """Converte dict de features para DataFrame pronto para o XGBoost."""
        row = {f: dados.get(f, 0) for f in FEATURES}
        return pd.DataFrame([row])

    def calcular_score_parametros(self, dados: dict) -> float:
        """
        Calcula score 0–100 baseado nos critérios definidos nos parâmetros.
        Combina os valores de cada feature com seus respectivos pesos.
        """
        params = carregar()
        componentes = params["componentes"]
        pesos = params["pesos"]

        score_total = 0.0
        peso_total  = 0.0

        for comp, config in componentes.items():
            if comp not in dados:
                continue
            valor = dados[comp]
            peso  = pesos.get(comp, 1.0)
            tipo  = config.get("tipo", "numerico")

            if tipo == "numerico":
                if "maximo_revenda" in config:
                    maximo = config["maximo_revenda"]
                    contrib = max(0.0, 1 - valor / max(maximo, 1) * 0.5) if valor <= maximo else 0.0
                else:
                    minimo  = config.get("minimo_revenda", 1)
                    contrib = min(valor / max(minimo * 2, 1), 1.0)
            else:
                opcoes  = config.get("opcoes", {})
                max_val = max(opcoes.values()) if opcoes else 1
                contrib = valor / max_val if max_val > 0 else 0.0

            score_total += contrib * peso
            peso_total  += peso

        if peso_total == 0:
            return 50.0
        return round((score_total / peso_total) * 100, 2)

    def checar_eliminatorios(self, dados: dict) -> str | None:
        params = carregar()
        regras = params.get("regras_eliminatorias", {})
        componentes = params.get("componentes", {})

        for comp, limiar in regras.items():
            if dados.get(comp, 1) <= limiar:
                desc = componentes.get(comp, {}).get("descricao", comp)
                return f"{desc} inoperante/quebrado"
        return None
