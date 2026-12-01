import json
import os

PARAMS_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "parameters.json")

DEFAULT_PARAMETERS = {
    "componentes": {
        "ram_gb":               {"descricao": "Memória RAM",              "tipo": "numerico",   "unidade": "GB",         "minimo_revenda": 4},
        "armazenamento_gb":     {"descricao": "Armazenamento",            "tipo": "numerico",   "unidade": "GB",         "minimo_revenda": 64},
        "bateria_saude_pct":    {"descricao": "Saúde da bateria",         "tipo": "numerico",   "unidade": "%",          "minimo_revenda": 60},
        "tela_condicao":        {"descricao": "Condição da tela",         "tipo": "categorico", "opcoes": {"otima": 3, "boa": 2, "ruim": 1, "quebrada": 0}, "minimo_revenda": 1},
        "placa_mae_ok":         {"descricao": "Placa-mãe funcional",      "tipo": "binario",    "opcoes": {"sim": 1, "nao": 0}, "minimo_revenda": 1},
        "processador_geracao":  {"descricao": "Geração do processador",   "tipo": "numerico",   "unidade": "ª geração",  "minimo_revenda": 5},
        "cooler_ok":            {"descricao": "Resfriamento OK",          "tipo": "binario",    "opcoes": {"sim": 1, "nao": 0}, "minimo_revenda": 1},
        "teclado_ok":           {"descricao": "Teclado funcional",        "tipo": "binario",    "opcoes": {"sim": 1, "nao": 0}, "minimo_revenda": 1},
        "condicao_geral":       {"descricao": "Condição geral do chassi", "tipo": "categorico", "opcoes": {"otima": 3, "boa": 2, "ruim": 1, "pessima": 0}, "minimo_revenda": 1},
        "idade_anos":           {"descricao": "Idade do aparelho",        "tipo": "numerico",   "unidade": "anos",       "maximo_revenda": 8},
    },
    "pesos": {
        "placa_mae_ok": 3.0, "tela_condicao": 2.0, "bateria_saude_pct": 1.5,
        "ram_gb": 1.5, "processador_geracao": 1.5, "armazenamento_gb": 1.0,
        "cooler_ok": 1.0, "condicao_geral": 1.2, "teclado_ok": 0.8, "idade_anos": 1.0
    },
    "regras_eliminatorias": {
        "placa_mae_ok": 0,
        "tela_condicao": 0
    }
}

def carregar() -> dict:
    _garantir_pasta()
    if not os.path.exists(PARAMS_FILE):
        salvar(DEFAULT_PARAMETERS)
        return DEFAULT_PARAMETERS
    with open(PARAMS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def salvar(params: dict) -> None:
    _garantir_pasta()
    with open(PARAMS_FILE, "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2, ensure_ascii=False)

def listar() -> list[dict]:
    params = carregar()
    return [
        {"nome": nome, "peso": params["pesos"].get(nome, 1.0),
         "eliminatorio": nome in params["regras_eliminatorias"], **config}
        for nome, config in params["componentes"].items()
    ]

def atualizar(nome: str, campos: dict) -> bool:
    params = carregar()
    if nome not in params["componentes"]:
        return False
    if "peso" in campos:
        params["pesos"][nome] = campos.pop("peso")
    params["componentes"][nome].update(campos)
    salvar(params)
    return True

def restaurar_padrao() -> None:
    salvar(DEFAULT_PARAMETERS)

def _garantir_pasta():
    os.makedirs(os.path.dirname(PARAMS_FILE), exist_ok=True)
