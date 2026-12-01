from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, field_validator


# Entrada: inspeção física


class InspecaoFisica(BaseModel):
    device_id: Optional[str] = Field(None, description="Identificador do dispositivo")
    tela_condicao: str = Field(..., description="otima | boa | ruim | quebrada")
    condicao_geral: str = Field(..., description="otima | boa | ruim | pessima")

    @field_validator("tela_condicao")
    @classmethod
    def validar_tela(cls, v):
        if v not in {"otima", "boa", "ruim", "quebrada"}:
            raise ValueError("tela_condicao deve ser: otima | boa | ruim | quebrada")
        return v

    @field_validator("condicao_geral")
    @classmethod
    def validar_geral(cls, v):
        if v not in {"otima", "boa", "ruim", "pessima"}:
            raise ValueError("condicao_geral deve ser: otima | boa | ruim | pessima")
        return v

# Entrada: fallback manual completo

class DispositivoManual(BaseModel):
    device_id: Optional[str]       = None
    ram_gb: float                  = Field(..., ge=1, le=256)
    armazenamento_gb: float        = Field(..., ge=8, le=8192)
    bateria_saude_pct: float       = Field(..., ge=0, le=100)
    processador_geracao: int       = Field(..., ge=1, le=20)
    idade_anos: float              = Field(..., ge=0, le=30)
    placa_mae_ok: str              = Field(..., description="sim | nao")
    cooler_ok: str                 = Field(..., description="sim | nao")
    teclado_ok: str                = Field(..., description="sim | nao")
    tela_condicao: str             = Field(..., description="otima | boa | ruim | quebrada")
    condicao_geral: str            = Field(..., description="otima | boa | ruim | pessima")

    @field_validator("placa_mae_ok", "cooler_ok", "teclado_ok")
    @classmethod
    def validar_binario(cls, v):
        if v not in {"sim", "nao"}:
            raise ValueError("Deve ser 'sim' ou 'nao'")
        return v

    @field_validator("tela_condicao")
    @classmethod
    def validar_tela(cls, v):
        if v not in {"otima", "boa", "ruim", "quebrada"}:
            raise ValueError("Valores válidos: otima | boa | ruim | quebrada")
        return v

    @field_validator("condicao_geral")
    @classmethod
    def validar_geral(cls, v):
        if v not in {"otima", "boa", "ruim", "pessima"}:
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

# Saída: resultado do detector


class ResultadoDetector(BaseModel):
    ram_gb: Optional[float]= None
    armazenamento_gb: Optional[float]= None
    bateria_saude_pct: Optional[float]= None
    processador_geracao: Optional[int]= None
    processador_nome: Optional[str]= None
    idade_anos: Optional[float]= None
    cooler_ok: Optional[str]= None
    placa_mae_ok: Optional[str]= None
    teclado_ok: Optional[str]= None
    sistema_operacional: str= ""
    erros: list[str]= []
    avisos: list[str]= []
    campos_pendentes: list[str]= []

# Saída: resultado da avaliação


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

# Saída: histórico

class AvaliacaoHistorico(BaseModel):
    id: int
    criado_em: datetime
    device_id: Optional[str]
    classificacao: str
    score_parametros: Optional[float]
    confianca: Optional[float]
    recomendacao: Optional[str]
    model_config = {"from_attributes": True}

# Saída: status do modelo

class StatusModelo(BaseModel):
    treinado: bool
    acuracia_treino: float
    acuracia_teste: float
    total_amostras: int
    importancia_features: dict[str, float]
    mlflow_run_id: Optional[str]

# Parâmetros

class AtualizarParametro(BaseModel):
    minimo_revenda: Optional[float] = None
    maximo_revenda: Optional[float] = None
    peso: Optional[float]= Field(None, ge=0.1, le=10.0)