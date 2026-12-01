from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, field_validator

#Entrada: Campo que o Usuario precisa informar

class InspecaoFisica(BaseModel):

    device_id: Optional[str] = Field(None, description="Identificador do dispositivo (ex: NB-001)")

    tela_condicao: str = Field(...,description="Condição visual da tela: otima | boa | ruim | quebrada")

    condicao_geral: str = Field(...,description="Estado do chassi/carcaça: otima | boa | ruim | pessima")

@field_validator("tela_condicao")
@classmethod
def validar_tela(cls, v):
    opcoes = {"otima", "boa", "ruim", "quebrada"}
    if v not in opcoes:
        raise ValueError(f"Condicao de tela deve ser uma de: {sorted(opcoes)}")
    return v

@field_validator("condicao_geral")
@classmethod
def validar_condicao_geral(cls,v):
    opcoes = {"otima", "boa", "ruim", "pessima"}
    if v not in opcoes:
        raise ValueError(f"Condicao geral deve ser uma de: {sorted}(opcoes)")
    return v

#Entrada Manual para testes/ detector não consegue ler

class DispositivoManual(BaseModel):

    device_id: Optional[str] = Field(None)
    ram_gb: float              = Field(..., ge=1, le=256)
    armazenamento_gb: float    = Field(..., ge=8, le=8192)
    bateria_saude_pct: float   = Field(..., ge=0, le=100)
    processador_geracao: int   = Field(..., ge=1, le=20)
    idade_anos: float          = Field(..., ge=0, le=30)
    placa_mae_ok: str          = Field(..., description="sim | nao")
    cooler_ok: str             = Field(..., description="sim | nao")
    teclado_ok: str            = Field(..., description="sim | nao")
    tela_condicao: str         = Field(..., description="otima | boa | ruim | quebrada")
    condicao_geral: str        = Field(..., description="otima | boa | ruim | pessima")

@field_validator("placa_mae_ok","cooler_ok","teclado_ok")
@classmethod
def validar_binario(cls, v):
    if v not in {"sim","nao"}:
        raise ValueError("Deve ser 'sim' ou 'não'")
    return v

@field_validator("tela_condicao")
@classmethod
def validar_tela(cls, v):
    if v not in {"otima","boa","ruim","quebrada"}:
        raise ValueError("Valores válidos: otima | boa | ruim | quebrada")
    return v

@field_validator("condicao_geral")
@classmethod
def validar_geral(cls, v):
    if v not in {"otima","boa","ruim","pessima"}:
        raise ValueError("Valores válidos: otima | boa | ruim | pessima")
    return v

def codificar(self) -> dict:
    return {
        "ram_gb":               self.ram_gb,
        "armazenamento_gb":     self.armazenamento_gb,
        "bateria_saude_pct":    self.bateria_saude_pct,
        "processador_geracao":  self.processador_geracao,
        "idade_anos":           self.idade_anos,
        "tela_condicao":        {"otima": 3, "boa": 2, "ruim": 1, "quebrada": 0}[self.tela_condicao],
        "placa_mae_ok":         {"sim": 1, "nao": 0}[self.placa_mae_ok],
        "cooler_ok":            {"sim": 1, "nao": 0}[self.cooler_ok],
        "teclado_ok":           {"sim": 1, "nao": 0}[self.teclado_ok],
        "condicao_geral":       {"otima": 3, "boa": 2, "ruim": 1, "pessima": 0}[self.condicao_geral],
    }

#Resultado do detector

class ResultadoDetector(BaseModel):

    ram_gb: Optional[float]
    armazenamento_gb: Optional[float]
    bateria_saude_pct: Optional[float]
    processador_geracao: Optional[int]
    processador_nome: Optional[str]
    idade_anos: Optional[float]
    cooler_ok: Optional[str]
    placa_mae_ok: Optional[str]
    teclado_ok: Optional[str]
    sistema_operacional: str
    erros: list[str]
    avisos: list[str]
    campos_pendentes: list[str]

#Resultados da Avaliação

class ShapContribuicao(BaseModel):
    feature: str
    descricao: str
    contribuicao_shap: float

class ResultadoAvaliacao(BaseModel):
    classificacao: str
    confianca: float
    score_parametros: float
    prob_ml_revenda: float
    eliminatorio: bool
    motivo_eliminatorio: Optional[str]
    recomendacao: str
    explicacao_shap: list[ShapContribuicao]

#Historico

class avaliacaoHistorico(BaseModel):
    id: int
    criado_em: datetime
    device_id: Optional[str]
    classificacao: str
    score_parametros: Optional[float]
    confianca: Optional[float]
    recomendacao: Optional[str]
    model_config = {"from_attributes": True}

#Status do Modelo

class StatusModelo(BaseModel):
    treinado: bool
    acuracia_treino: float
    acuracia_teste: float
    total_amostras: int
    importancia_features: dict[str, float]
    mlflow_run_id: Optional[str]

#Parametros

class AtualizarParametro(BaseModel):
    minimo_revenda: Optional[float] = None
    maximo_revenda: Optional[float] = None
    peso: Optional[float] = Field(None, ge=0.1, le=10.0)
