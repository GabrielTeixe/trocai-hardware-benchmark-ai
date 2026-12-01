import pandas as pd
import mlflow
import mlflow.xgboost

from app.ml.modelo import ModeloXGBoost
from app.ml.feature_engineering import FeatureEngine
from app.ml.dataset import gerar
from app.ml.model_loader import salvar, carregar
from app.core.config import MLFLOW_URI, MLFLOW_EXPERIMENT, SCORE_REVENDA_MINIMO
from app.core.logging import get_logger

logger = get_logger(__name__)

mlflow.set_tracking_uri(MLFLOW_URI)
mlflow.set_experiment(MLFLOW_EXPERIMENT)


class Pipeline:

    def __init__(self):
        self.modelo         = ModeloXGBoost()
        self.feature_engine = FeatureEngine()
        self.metricas: dict = {}
        self.mlflow_run_id: str | None = None
        self._carregar()

    # Treino

    def treinar(self, dados_reais: pd.DataFrame | None = None,
                callback=None) -> dict:

        df = gerar()
        if dados_reais is not None and len(dados_reais) > 0:
            df = pd.concat([df, dados_reais], ignore_index=True)
            logger.info(f"{len(dados_reais)} avaliações reais adicionadas ao treino.")

        with mlflow.start_run() as run:
            self.mlflow_run_id = run.info.run_id
            metricas = self.modelo.treinar(df, callback=callback)

            mlflow.log_params({
                "total_amostras": metricas["total_amostras"],
                "amostras_reais": len(dados_reais) if dados_reais is not None else 0,
            })
            mlflow.log_metrics({k: v for k, v in metricas.items()
                                if isinstance(v, float)})
            mlflow.xgboost.log_model(self.modelo.clf, artifact_path="modelo")

        self.metricas = metricas
        salvar({
            "clf":           self.modelo.clf,
            "metricas":      metricas,
            "mlflow_run_id": self.mlflow_run_id,
        })

        logger.info(f"Pipeline treinado. Run MLflow: {self.mlflow_run_id}")
        return {**metricas, "mlflow_run_id": self.mlflow_run_id}

    #Predição

    def predizer(self, dados: dict) -> dict:
        motivo = self.feature_engine.checar_eliminatorios(dados)
        if motivo:
            return self._resultado(
                classificacao="lixo_eletronico", confianca=1.0,
                score_params=0.0, prob_ml=0.0,
                eliminatorio=True, motivo=motivo, shap={}
            )

        score_params = self.feature_engine.calcular_score_parametros(dados)
        X            = self.feature_engine.para_dataframe(dados)
        prob_ml      = self.modelo.predict_proba(X)

        confianca_revenda = prob_ml * 0.6 + (score_params / 100.0) * 0.4
        classificacao     = "revenda" if confianca_revenda >= SCORE_REVENDA_MINIMO else "lixo_eletronico"
        confianca         = confianca_revenda if classificacao == "revenda" else 1 - confianca_revenda

        return self._resultado(
            classificacao=classificacao, confianca=confianca,
            score_params=score_params, prob_ml=prob_ml * 100,
            eliminatorio=False, motivo=None, shap={}
        )

    # Status
    def status(self) -> dict:
        return {
            "treinado":             self.modelo.treinado,
            "mlflow_run_id":        self.mlflow_run_id,
            "importancia_features": self.metricas.get("importancia_features", {}),
            "acuracia_treino":      self.metricas.get("acuracia_treino", 0.0),
            "acuracia_teste":       self.metricas.get("acuracia_teste", 0.0),
        }

    # Interno

    def _carregar(self):
        payload = carregar()
        if payload:
            self.modelo.clf    = payload.get("clf")
            self.metricas      = payload.get("metricas", {})
            self.mlflow_run_id = payload.get("mlflow_run_id")

    def _resultado(self, classificacao, confianca, score_params,
                   prob_ml, eliminatorio, motivo, shap) -> dict:
        return {
            "classificacao":       classificacao,
            "confianca":           round(confianca, 4),
            "score_parametros":    round(score_params, 2),
            "prob_ml_revenda":     round(prob_ml, 2),
            "eliminatorio":        eliminatorio,
            "motivo_eliminatorio": motivo,
            "recomendacao":        self._recomendacao(classificacao, score_params),
            "explicacao_shap":     shap,
        }

    def _recomendacao(self, classificacao: str, score: float) -> str:
        if classificacao == "revenda":
            if score >= 80:
                return "Apto para revenda — excelente estado. Valor de mercado alto."
            elif score >= 60:
                return "Apto para revenda — bom estado. Pequenos ajustes podem valorizar."
            elif score >= 40:
                return "Revenda possível — estado razoável. Preço reduzido recomendado."
        return "Descarte recomendado — encaminhar para reciclagem de lixo eletrônico."


# Instância global compartilhada por todos os services
pipeline = Pipeline()