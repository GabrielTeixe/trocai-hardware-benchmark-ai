import json
from datetime import datetime
from sqlalchemy import Integer, Float, String, DateTime, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.database.connection import Base

class Avaliacao(Base):

    __tablename__ = "avaliacoes"

    id: Mapped[str] = mapped_column(Integer, primary_key=True, autoincrement=True)
    criado_em: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    #IDENTIFICAÇÃO
    device_id: Mapped[str] = mapped_column(String(100), nullable=True)

    #FEATURES DO DISPOSITIVO

    ram_gb: Mapped[float] = mapped_column(Float, nullable=False)
    armazenamento_gb: Mapped[float] = mapped_column(Float, nullable=False)
    bateria_saude_pct: Mapped[float] = mapped_column(Float, nullable=False)
    tela_condicao: Mapped[int] = mapped_column(Integer, nullable=False)
    placa_mae_ok: Mapped[int] = mapped_column(Integer, nullable=False)
    processador_geracao: Mapped[int] = mapped_column(Integer, nullable=False)
    cooler_ok: Mapped[int] = mapped_column(Integer, nullable=False)
    teclado_ok: Mapped[int] = mapped_column(Integer, nullable=False)
    condicao_geral: Mapped[int] = mapped_column(Integer, nullable=False)
    idade_anos:Mapped[float] = mapped_column(Float, nullable=False)

    #RESULTADO

    classificacao: Mapped[str] = mapped_column(String(30), nullable=False)
    score_parametros: Mapped[float] = mapped_column(Float, nullable=True)
    confianca: Mapped[float] = mapped_column(Float, nullable=True)
    recomendacao: Mapped[str] = mapped_column(Text, nullable=True)

    shap_values_json: Mapped[str] = mapped_column(Text, nullable=True)

    def set_shap(self, shap_dict: dict):
        self.shap_values_json = json.dumps(shap_dict)

    def get_shap(self) -> dict:
        if self.shap_values_json:
            return json.loads(self.shap_values_json)
        return {}