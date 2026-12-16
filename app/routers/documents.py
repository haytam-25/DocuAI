from app.config import MAX_FILE_SIZE
from app.services.chunking import crear_chunks
from app.services.documents import (listar_documento,leer_documento,crear_documento_service,
                           guardar_archivo_service,ArchivoDemasiadoGrandeError,
                           ExtensionNoPermitidaError)
from app.services.pdf import extraer_texto_pdf,PdfNoProcesableError

from app.schemas import Chunk, DocumentCreate, DocumentResponse, DocumentUploadResponse, PaginaDocumento

from fastapi import FastAPI,HTTPException,status,UploadFile,File


from fastapi import APIRouter

router= APIRouter(
    prefix="/documents",
    tags=["Documentos"]
)


@router.get("")
def obtener_lista_documentos():

    lista = listar_documento()
    return { "documents": lista }


@router.get("/{nombre}")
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


@router.post("",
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

from app.services.documents import eliminar_documento_service

@router.delete("/{nombre}",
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

@router.post("/upload",
          response_model=DocumentUploadResponse,
          status_code=status.HTTP_201_CREATED)

async def subir_archivos(archivo: UploadFile = File(...)):
    if not archivo.filename:
        raise HTTPException(
            status_code=400,
            detail="Nombre de archivo no valido"
        )

    contenido= await archivo.read(MAX_FILE_SIZE + 1)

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



def obtener_paginas(nombre: str) -> list[PaginaDocumento]:
    try:
        return extraer_texto_pdf(nombre)
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
            ) from e
    except FileNotFoundError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e)
            ) from e
    except PdfNoProcesableError as e:
        raise HTTPException(
            status_code=422,
            detail=str(e)
            ) from e
    except OSError as e:
        raise HTTPException(
            status_code=500,
            detail="Error interno al leer el PDF"
            ) from e
    

@router.get("/{nombre}/pages", response_model=list[PaginaDocumento])
def leer_pdf_paginas(nombre:str):

    return obtener_paginas(nombre)
    

@router.get("/{nombre}/chunks", response_model=list[Chunk])
def creacion_chunks(nombre:str):
    lista_paginas= obtener_paginas(nombre)

    return crear_chunks(lista_paginas)
