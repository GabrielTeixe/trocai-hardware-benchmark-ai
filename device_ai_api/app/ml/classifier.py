import os
import joblib
import mlflow
import mlflow.xgboost
import pandas as pd

from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score

from app.ml.dataset import gerar, FEATURES
from app.ml.parametros import carregar
from app.core.config import DATA_DIR

MODEL_PATH = str(DATA_DIR / "modelo.pkl")
mlflow.set_tracking_uri(f"sqlite:///{DATA_DIR / 'mlflow.db'}")
mlflow.set_experiment("dispositivo_ia")


class ClassificadorDispositivo:

    def __init__(self):
        self.modelo: XGBClassifier | None = None
        self.acuracia_treino: float       = 0.0
        self.acuracia_teste: float        = 0.0
        self.f1_score: float              = 0.0
        self.auc_roc: float               = 0.0
        self.importancia_features: dict   = {}
        self.mlflow_run_id: str | None    = None
        self._carregar_modelo_salvo()

    # Treino

    def treinar(self, dados_extras: pd.DataFrame | None = None,
                callback=None) -> dict:

        self._log(callback, "Gerando dataset sintético...")
        df_sintetico = gerar()

        if dados_extras is not None and len(dados_extras) > 0:
            self._log(callback, f"Adicionando {len(dados_extras)} avaliações reais ao treino...")
            df = pd.concat([df_sintetico, dados_extras], ignore_index=True)
        else:
            df = df_sintetico

        # Garantir que todas as features existam
        for col in FEATURES:
            if col not in df.columns:
                df[col] = 0

        X = df[FEATURES].fillna(0)
        y = (df["label"] == "revenda").astype(int)

        self._log(callback, f"Dataset: {len(df)} amostras — dividindo treino/teste...")
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )

        params_xgb = {
            "n_estimators":      200,
            "max_depth":         6,
            "learning_rate":     0.1,
            "subsample":         0.8,
            "colsample_bytree":  0.8,
            "eval_metric":       "logloss",
            "random_state":      42,
            "n_jobs":            -1,
        }

        self._log(callback, "Treinando XGBoost...")

        with mlflow.start_run() as run:
            self.mlflow_run_id = run.info.run_id

            mlflow.log_params(params_xgb)
            mlflow.log_param("total_amostras", len(df))

            self.modelo = XGBClassifier(**params_xgb)
            self.modelo.fit(
                X_train, y_train,
                eval_set=[(X_test, y_test)],
                verbose=False
            )

            y_pred_train = self.modelo.predict(X_train)
            y_pred_test  = self.modelo.predict(X_test)
            y_proba_test = self.modelo.predict_proba(X_test)[:, 1]

            self.acuracia_treino = accuracy_score(y_train, y_pred_train)
            self.acuracia_teste  = accuracy_score(y_test,  y_pred_test)
            self.f1_score        = f1_score(y_test, y_pred_test)
            self.auc_roc         = roc_auc_score(y_test, y_proba_test)

            cv_scores = cross_val_score(
                self.modelo, X, y,
                cv=StratifiedKFold(5), scoring="accuracy", n_jobs=-1
            )

            self.importancia_features = {
                feat: round(float(imp), 4)
                for feat, imp in zip(FEATURES, self.modelo.feature_importances_)
            }

            mlflow.log_metrics({
                "acuracia_treino": self.acuracia_treino,
                "acuracia_teste":  self.acuracia_teste,
                "f1_score":        self.f1_score,
                "auc_roc":         self.auc_roc,
                "cv_media":        float(cv_scores.mean()),
                "cv_std":          float(cv_scores.std()),
            })

            mlflow.xgboost.log_model(self.modelo, artifact_path="modelo_xgboost")

        self._log(callback, f"Acurácia treino:  {self.acuracia_treino*100:.1f}%")
        self._log(callback, f"Acurácia teste:   {self.acuracia_teste*100:.1f}%")
        self._log(callback, f"F1-Score:         {self.f1_score:.4f}")
        self._log(callback, f"AUC-ROC:          {self.auc_roc:.4f}")
        self._log(callback, f"CV Acurácia:      {cv_scores.mean()*100:.1f}% ± {cv_scores.std()*100:.1f}%")
        self._log(callback, f"MLflow run ID:    {self.mlflow_run_id}")
        self._log(callback, "Salvando modelo localmente...")
        self._persistir()

        return {
            "acuracia_treino":      round(self.acuracia_treino, 4),
            "acuracia_teste":       round(self.acuracia_teste, 4),
            "f1_score":             round(self.f1_score, 4),
            "auc_roc":              round(self.auc_roc, 4),
            "cv_acuracia_media":    round(float(cv_scores.mean()), 4),
            "total_amostras":       len(df),
            "importancia_features": self.importancia_features,
            "mlflow_run_id":        self.mlflow_run_id,
        }

    # Predição

    def predizer(self, dados: dict) -> dict:
        motivo = self._checar_eliminatorio(dados)
        if motivo:
            return self._montar_resultado(
                classificacao="lixo_eletronico", confianca=1.0, score_params=0.0,
                prob_ml=0.0, eliminatorio=True, motivo=motivo, shap_vals={}
            )

        score_params = self._calcular_score_parametros(dados)
        prob_ml, shap_vals = self._predizer_ml(dados)

        confianca_revenda = prob_ml * 0.6 + (score_params / 100) * 0.4
        classificacao = "revenda" if confianca_revenda >= 0.5 else "lixo_eletronico"
        confianca = confianca_revenda if classificacao == "revenda" else 1 - confianca_revenda

        return self._montar_resultado(
            classificacao=classificacao, confianca=confianca,
            score_params=score_params, prob_ml=prob_ml * 100,
            eliminatorio=False, motivo=None, shap_vals=shap_vals
        )

    # Status

    def status(self) -> dict:
        return {
            "treinado":             self.modelo is not None,
            "acuracia_treino":      round(self.acuracia_treino, 4),
            "acuracia_teste":       round(self.acuracia_teste, 4),
            "importancia_features": self.importancia_features,
            "mlflow_run_id":        self.mlflow_run_id,
        }

    #Lógica interna

    def _checar_eliminatorio(self, dados: dict) -> str | None:
        params = carregar()
        for comp, limiar in params.get("regras_eliminatorias", {}).items():
            if dados.get(comp, 1) <= limiar:
                desc = params["componentes"].get(comp, {}).get("descricao", comp)
                return f"{desc} inoperante/quebrado"
        return None

    def _calcular_score_parametros(self, dados: dict) -> float:
        params = carregar()
        componentes = params["componentes"]
        pesos = params["pesos"]
        score = 0.0
        peso_total = 0.0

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

            score      += contrib * peso
            peso_total += peso

        if peso_total == 0:
            return 50.0
        return round((score / peso_total) * 100, 2)

    def _predizer_ml(self, dados: dict) -> tuple[float, dict]:
        if self.modelo is None:
            return 0.5, {}

        X = pd.DataFrame([{f: dados.get(f, 0) for f in FEATURES}])
        prob = float(self.modelo.predict_proba(X)[0][1])

        shap_vals = {}
        try:
            import shap
            explainer = shap.TreeExplainer(self.modelo)
            values    = explainer.shap_values(X)
            shap_vals = {feat: round(float(val), 4)
                         for feat, val in zip(FEATURES, values[0])}
        except Exception:
            pass

        return prob, shap_vals

    def _montar_resultado(self, classificacao, confianca, score_params,
                          prob_ml, eliminatorio, motivo, shap_vals) -> dict:
        params = carregar()
        componentes = params["componentes"]

        explicacao = [
            {
                "feature":           feat,
                "descricao":         componentes.get(feat, {}).get("descricao", feat),
                "contribuicao_shap": val
            }
            for feat, val in sorted(shap_vals.items(), key=lambda x: abs(x[1]), reverse=True)
        ]

        return {
            "classificacao":       classificacao,
            "confianca":           round(confianca, 4),
            "score_parametros":    round(score_params, 2),
            "prob_ml_revenda":     round(prob_ml, 2),
            "eliminatorio":        eliminatorio,
            "motivo_eliminatorio": motivo,
            "recomendacao":        self._recomendacao(classificacao, score_params),
            "explicacao_shap":     explicacao,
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

    def _carregar_modelo_salvo(self):
        if not os.path.exists(MODEL_PATH):
            return
        dados = joblib.load(MODEL_PATH)
        self.modelo               = dados.get("modelo")
        self.acuracia_treino      = dados.get("acuracia_treino", 0.0)
        self.acuracia_teste       = dados.get("acuracia_teste",  0.0)
        self.f1_score             = dados.get("f1_score",        0.0)
        self.auc_roc              = dados.get("auc_roc",         0.0)
        self.importancia_features = dados.get("importancia_features", {})
        self.mlflow_run_id        = dados.get("mlflow_run_id")

    def _persistir(self):
        os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
        joblib.dump({
            "modelo":               self.modelo,
            "acuracia_treino":      self.acuracia_treino,
            "acuracia_teste":       self.acuracia_teste,
            "f1_score":             self.f1_score,
            "auc_roc":              self.auc_roc,
            "importancia_features": self.importancia_features,
            "mlflow_run_id":        self.mlflow_run_id,
        }, MODEL_PATH)

    @staticmethod
    def _log(callback, msg: str):
        if callback:
            callback(msg)


# Instância global reutilizada por todas as rotas
classificador = ClassificadorDispositivo()