from app.services.documents import (
    eliminar_documento_service,
    validar_ruta_documento
)

from app.services.vector_store import (
    obtener_coleccion,
    eliminar_chunks_documento
)

def eliminar_documento(nombre: str) -> None:

    archivo = validar_ruta_documento(nombre)

    if not archivo.exists():
        raise FileNotFoundError("El archivo no existe")

    if archivo.suffix == ".pdf":
        coleccion = obtener_coleccion()

        eliminar_chunks_documento(
            nombre,
            coleccion
        )

    eliminar_documento_service(nombre)