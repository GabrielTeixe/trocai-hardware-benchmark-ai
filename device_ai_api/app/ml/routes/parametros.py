from fastapi import APIRouter, HTTPException
from app.ml.parametros import listar, atualizar, restaurar_padrao

router = APIRouter(prefix="/parametros", tags=["Parâmetros"])


@router.get("/", summary="Listar todos os parâmetros")
def listar_parametros():
    return listar()


@router.put("/{nome}", summary="Atualizar um parâmetro")
def atualizar_parametro(nome: str, body: dict):
    if not body:
        raise HTTPException(status_code=400, detail="Nenhum campo para atualizar.")
    ok = atualizar(nome, body)
    if not ok:
        raise HTTPException(status_code=404, detail=f"Parâmetro '{nome}' não encontrado.")
    return {"mensagem": f"Parâmetro '{nome}' atualizado.", "campos": body}


@router.post("/restaurar", summary="Restaurar parâmetros para o padrão")
def restaurar():
    restaurar_padrao()
    return {"mensagem": "Parâmetros restaurados para o padrão."}