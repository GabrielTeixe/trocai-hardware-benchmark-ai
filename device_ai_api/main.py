from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database.connection import criar_tabelas
from app.ml.routes import avaliar, modelo, parametros, historico
from app.core.config import API_TITLE, API_VERSION, API_DESCRIPTION, CORS_ORIGINS

app = FastAPI(
    title=API_TITLE,
    description=API_DESCRIPTION,
    version=API_VERSION,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(avaliar.router)
app.include_router(parametros.router)
app.include_router(modelo.router)
app.include_router(historico.router)

@app.on_event("startup")
def startup():
    criar_tabelas()

@app.get("/", tags=["Geral"])
def raiz():
    return {
        "projeto": "IA de Avaliação de Dispositivos",
        "versao":  API_VERSION,
        "docs":    "/docs",
        "status":  "online"
    }