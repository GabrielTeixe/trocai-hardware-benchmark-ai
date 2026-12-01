import random
import numpy as np
import pandas as pd
from app.core.logging import get_logger

logger = get_logger(__name__)

FEATURES = [
    "ram_gb", "armazenamento_gb", "bateria_saude_pct", "tela_condicao",
    "placa_mae_ok", "processador_geracao", "cooler_ok", "teclado_ok",
    "condicao_geral", "idade_anos"
]

def gerar(n: int = 600) -> pd.DataFrame:
    """Gera dataset sintético para treino inicial."""
    random.seed(42)
    np.random.seed(42)
    rows = []
    for _ in range(n):
        row = {
            "ram_gb":              random.choice([2, 4, 8, 16, 32]),
            "armazenamento_gb":    random.choice([32, 64, 128, 256, 512, 1024]),
            "bateria_saude_pct":   random.randint(10, 100),
            "tela_condicao":       random.randint(0, 3),
            "placa_mae_ok":        random.choices([0, 1], weights=[0.2, 0.8])[0],
            "processador_geracao": random.randint(1, 14),
            "cooler_ok":           random.choices([0, 1], weights=[0.15, 0.85])[0],
            "teclado_ok":          random.choices([0, 1], weights=[0.1, 0.9])[0],
            "condicao_geral":      random.randint(0, 3),
            "idade_anos":          random.randint(0, 12),
        }
        row["label"] = _rotular(row)
        rows.append(row)
    logger.info(f"Dataset sintético gerado: {n} amostras.")
    return pd.DataFrame(rows)

def _rotular(row: dict) -> str:
    if row["placa_mae_ok"] == 0 or row["tela_condicao"] == 0 or row["idade_anos"] > 10:
        return "lixo_eletronico"
    score = 0
    score += (row["ram_gb"] >= 4) * 20
    score += (row["armazenamento_gb"] >= 64) * 15
    score += (row["bateria_saude_pct"] / 100) * 20
    score += (row["tela_condicao"] / 3) * 15
    score += row["placa_mae_ok"] * 10
    score += min(row["processador_geracao"] / 12, 1) * 10
    score += row["cooler_ok"] * 5
    score += row["teclado_ok"] * 3
    score += (row["condicao_geral"] / 3) * 10
    score -= row["idade_anos"] * 1.5
    return "revenda" if score >= 45 else "lixo_eletronico"