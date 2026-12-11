from fastapi import FastAPI,HTTPException,Query,status,UploadFile,File

from app.config import APP_NAME
from app.services.documents import buscar_palabra

from app.routers import documents,ai

import logging

logging.basicConfig(level=logging.INFO)



app=FastAPI(
    title=APP_NAME,
    description="asistente documental con inteligencia artificial",
    version="0.1.0"
)

app.include_router(documents.router)
app.include_router(ai.router)

@app.get("/")
def inicio():
    return {"message": "Bienvenido a DocuAI"}


@app.get("/search")
def busca_palabra(palabra:str = Query(min_length=1, max_length=200)):

    try:
        resultados= buscar_palabra(palabra)
        return{
            "palabra": palabra,
            "resultados": resultados
        }
    except OSError:
        raise HTTPException(
            status_code=500,
            detail="Error al busacar la palabra"
        )
