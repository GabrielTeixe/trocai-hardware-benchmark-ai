import os
from pathlib import Path

#DIRETORIO BASE

ROOT_DIR   = Path(__file__).resolve().parents[2]
APP_DIR    = ROOT_DIR / "app"
DATA_DIR   = ROOT_DIR / "data"
MLRUNS_DIR = ROOT_DIR / "mlruns"
LOGS_DIR   = ROOT_DIR / "logs"

# Garante que as pastas existam
for _dir in (DATA_DIR, MLRUNS_DIR, LOGS_DIR):
    _dir.mkdir(parents=True, exist_ok=True)

#BANCO DE DADOS

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"sqlite:///{DATA_DIR / 'dispositivos.db'}"
)

#MODELO ML

MODEL_PATH      = DATA_DIR / "modelo.pkl"
PARAMS_PATH     = DATA_DIR / "parameters.json"
MLFLOW_URI = f"sqlite:///{DATA_DIR / 'mlflow.db'}"
MLFLOW_EXPERIMENT = "dispositivo_ia"

# API

API_TITLE       = "IA de Avaliação de Dispositivos Eletrônicos"
API_VERSION     = "2.0.0"
API_DESCRIPTION = (
    "Classifica notebooks como revenda ou lixo eletrônico. "
    "Usa XGBoost, SHAP para explicabilidade e MLflow para rastreamento."
)

CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")

# SEGURANÇA

SECRET_KEY   = os.getenv("SECRET_KEY")
API_KEY      = os.getenv("API_KEY", "")          # vazio = sem autenticação
TOKEN_EXPIRE = int(os.getenv("TOKEN_EXPIRE", 60)) # minutos

# DETECÇÃO DE HARDWARE

# Temperatura máxima da CPU antes de considerar cooler com problema
TEMP_CPU_LIMITE = float(os.getenv("TEMP_CPU_LIMITE", 95))

#ML
SCORE_REVENDA_MINIMO = float(os.getenv("SCORE_REVENDA_MINIMO", 0.5))

XGB_PARAMS = {
    "n_estimators":      int(os.getenv("XGB_N_ESTIMATORS", 200)),
    "max_depth":         int(os.getenv("XGB_MAX_DEPTH", 6)),
    "learning_rate":     float(os.getenv("XGB_LEARNING_RATE", 0.1)),
    "subsample":         float(os.getenv("XGB_SUBSAMPLE", 0.8)),
    "colsample_bytree":  float(os.getenv("XGB_COLSAMPLE", 0.8)),
    "eval_metric":       "logloss",
    "random_state":      42,
    "n_jobs":            -1,
}