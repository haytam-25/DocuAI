# EJERCICIO 1 

# from app.documents import listar_documentos,leer_documento,buscar_palabra


# print(listar_documentos())

# contenido = leer_documento("docker.txt")
# print(contenido)

# print(buscar_palabra("contenedor"))


from fastapi import FastAPI,HTTPException,Query,status,UploadFile,File

from app.schemas import DocumentCreate, DocumentResponse, DocumentUploadResponse

from app.documents import (listar_documento,leer_documento,buscar_palabra,crear_documento_service,
                           guardar_archivo_service,ArchivoDemasiadoGrandeError,
                           ExtensionNoPermitidaError,)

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

    lista = listar_documento()
    return { "documents": lista }


@app.get("/documents/{nombre}")
def obtener_documento(nombre: str):

    try:
        contenido = leer_documento(nombre)
        return {
            "nombre": nombre,
            "contenido": contenido
        }

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Nombre de archivo no permitido"
        )

    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Documento no encontrado"
        )

    except OSError:
        raise HTTPException(
            status_code=500,
            detail="Error interno al leer el documento"
        )

    

@app.get("/search")
def busca_palabra(palabra:str = Query(min_length=1, max_length=200)):

    resultados= buscar_palabra(palabra)

    return{
        "palabra": palabra,
        "resultados": resultados
    }


@app.post("/documents",
          response_model=DocumentResponse,
          status_code=status.HTTP_201_CREATED
          )
def crear_documento(request: DocumentCreate):
    try:
        crear_documento_service(request.nombre,request.contenido)
        return request
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
    except FileExistsError as e:
        raise HTTPException(
            status_code=409,
            detail=str(e)
        )
    except OSError:
        raise HTTPException(
            status_code=500,
            detail="Error interno al guardar"
        )

from app.documents import eliminar_documento_service

@app.delete("/documents/{nombre}",
            status_code=status.HTTP_204_NO_CONTENT)
def eliminar_archivo(nombre:str):

    try:
        eliminar_documento_service(nombre)
    except FileNotFoundError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e)
        )
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
    except OSError as e:
        raise HTTPException(
            status_code=500,
            detail="Error interno al eliminar el documento"
        )

@app.post("/documents/upload",
          response_model=DocumentUploadResponse,
          status_code=status.HTTP_201_CREATED)

async def subir_archivos(archivo: UploadFile = File(...)):
    if not archivo.filename:
        raise HTTPException(
            status_code=400,
            detail="Nombre de archivo no valido"
        )

    contenido= await archivo.read()

    try:
        guardar_archivo_service(archivo.filename,contenido)
        return DocumentUploadResponse(
            nombre=archivo.filename,
            tamaño=len(contenido)
        )
    except ExtensionNoPermitidaError as e:
        raise HTTPException(
            status_code=415,
            detail=str(e)
        )
    except ArchivoDemasiadoGrandeError as e:
        raise HTTPException(
            status_code=413,
            detail=str(e)
        )
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
    except FileExistsError as e:
        raise HTTPException(
            status_code=409,
            detail=str(e)
        )
    except OSError:
        raise HTTPException(
            status_code=500,
            detail="Error interno al guardar"
        )