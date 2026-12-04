# EJERCICIO 1 

# from app.documents import listar_documentos,leer_documento,buscar_palabra


# print(listar_documentos())

# contenido = leer_documento("docker.txt")
# print(contenido)

# print(buscar_palabra("contenedor"))


from fastapi import FastAPI
from app.documents import listar_documentos,leer_documento,buscar_palabra


app=FastAPI(
    title="DocuAI",
    description="asistente documental con inteligencia artificial",
    version="0.1.0"
)

@app.get("/")
def inicio():
    return {"message": "Bienvenido a DocuAI"}


@app.get("/documents")
def obtener_lista_documentos():

    lista = listar_documentos()
    return { "documents": lista }


@app.get("/documents/{nombre}")
def obtener_documento(nombre: str):

    contenido=leer_documento(nombre)

    return {
        "nombre": nombre,
        "contenido": contenido
    }

@app.get("/search")
def busca_palabra(palabra:str):

    resultados= buscar_palabra(palabra)

    return{
        "palabra": palabra,
        "resultados": resultados
    }