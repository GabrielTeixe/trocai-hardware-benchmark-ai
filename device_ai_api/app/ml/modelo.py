#Responsável apenas por treinar e fazer predict — sem lógica de negócio.

import pandas as pd
from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score

from app.ml.dataset import FEATURES
from app.core.config import XGB_PARAMS
from app.core.logging import get_logger

logger = get_logger(__name__)


class ModeloXGBoost:
    """
    Encapsula o XGBClassifier.
    Recebe DataFrame pronto e devolve métricas e probabilidades
    """
    def __init__(self):
        self.clf: XGBClassifier | None = None

    def treinar(self, df: pd.DataFrame, callback=None) -> dict:

        for col in FEATURES:
            if col not in df.columns:
                df[col] = 0

        X = df[FEATURES].fillna(0)
        y = (df["label"] == "revenda").astype(int)

        self._log(callback, f"Dividindo {len(df)} amostras em treino/teste...")
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )

        self._log(callback, "Treinando XGBoost...")
        self.clf = XGBClassifier(**XGB_PARAMS)
        self.clf.fit(
            X_train, y_train,
            eval_set=[(X_test, y_test)],
            verbose=False
        )

        # Métricas
        y_pred_train  = self.clf.predict(X_train)
        y_pred_test   = self.clf.predict(X_test)
        y_proba_test  = self.clf.predict_proba(X_test)[:, 1]

        acuracia_treino = accuracy_score(y_train, y_pred_train)
        acuracia_teste  = accuracy_score(y_test,  y_pred_test)
        f1              = f1_score(y_test, y_pred_test)
        auc             = roc_auc_score(y_test, y_proba_test)

        cv = cross_val_score(
            self.clf, X, y,
            cv=StratifiedKFold(5), scoring="accuracy", n_jobs=-1
        )

        importancias = {
            feat: round(float(imp), 4)
            for feat, imp in zip(FEATURES, self.clf.feature_importances_)
        }

        self._log(callback, f"Acurácia treino:  {acuracia_treino*100:.1f}%")
        self._log(callback, f"Acurácia teste:   {acuracia_teste*100:.1f}%")
        self._log(callback, f"F1-Score:         {f1:.4f}")
        self._log(callback, f"AUC-ROC:          {auc:.4f}")
        self._log(callback, f"CV Acurácia:      {cv.mean()*100:.1f}% ± {cv.std()*100:.1f}%")

        return {
            "acuracia_treino":      round(acuracia_treino, 4),
            "acuracia_teste":       round(acuracia_teste, 4),
            "f1_score":             round(f1, 4),
            "auc_roc":              round(auc, 4),
            "cv_acuracia_media":    round(float(cv.mean()), 4),
            "cv_acuracia_std":      round(float(cv.std()), 4),
            "importancia_features": importancias,
            "total_amostras":       len(df),
        }

    def predict_proba(self, X: pd.DataFrame) -> float:
        """Retorna P(revenda) para uma amostra."""
        if self.clf is None:
            return 0.5
        return float(self.clf.predict_proba(X)[0][1])

    @property
    def treinado(self) -> bool:
        return self.clf is not None

    @staticmethod
    def _log(callback, msg: str):
        logger.info(msg)
        if callback:
            callback(msg)