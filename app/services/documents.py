from pathlib import Path
import re

import logging

from app.config import DOCUMENTS_DIR, EXTENSIONES_PERMITIDAS,MAX_FILE_SIZE



class ExtensionNoPermitidaError(ValueError):
    pass


class ArchivoDemasiadoGrandeError(ValueError):
    pass


logger=logging.getLogger(__name__)


def listar_documento() -> list[str]:

    lista_documentos= []

    for documento in DOCUMENTS_DIR.iterdir():

        if documento.is_file() and not documento.is_symlink() and documento.suffix in EXTENSIONES_PERMITIDAS:
            lista_documentos.append(documento.name)
    return lista_documentos

def leer_documento(nombre: str) -> str:

  archivo=validar_ruta_documento(nombre)
  if archivo.suffix != ".txt":
     raise ValueError("Esta operación solo admite archivos .txt")

  try:
    return archivo.read_text(encoding="utf-8")
  except FileNotFoundError as e:
    # Relanzamos la excepción con un mensaje descriptivo (similar a throw new ... en Java)
    raise FileNotFoundError(
        f"El documento '{nombre}' no existe"
    ) from e
  except UnicodeDecodeError as e:
      logger.exception("Error de codificación del documento")
      raise OSError("No se pudo leer el contenido") from e
  except OSError as e:
    # OSError engloba errores de lectura/permisos (reemplaza al antiguo IOError)
    logger.exception("Error inesperado de disco al procesar '%s'", nombre)
    raise OSError(f"No se pudo leer el documento '{nombre}': {e}") from e


def buscar_palabra(palabra : str):

    lista_documentos_con_palabras=[]
    for documento in listar_documento():
        if Path(documento).suffix == ".txt":
           contenido_documento=leer_documento(documento)
           if(palabra.lower() in contenido_documento.lower()):
              lista_documentos_con_palabras.append(documento)

    return lista_documentos_con_palabras


def crear_documento_service(nombre: str, contenido: str) -> None:
    
   archivo=validar_ruta_documento(nombre)
   if archivo.suffix != ".txt":
      raise ValueError("Esta operación solo admite archivos .txt")

   try:
      with archivo.open("x",encoding="utf-8") as fichero:
         fichero.write(contenido)
         logger.info("Documento creado")

   except FileExistsError as e:
      raise FileExistsError("El archivo ya existe") from e
   except OSError as e:
      logger.exception("Error inesperado de disco al procesar '%s'", nombre)
      raise OSError("Error al guardar") from e
   


def eliminar_documento_service(nombre: str) -> None:
   
   archivo=validar_ruta_documento(nombre)

   try:
      archivo.unlink()
      logger.info("Archivo eliminado")
   except FileNotFoundError as e:
      raise FileNotFoundError("El nombre del archivo no existe") from e
   except OSError as e:
      logger.exception("Error inesperado de disco al procesar '%s'", nombre)
      raise OSError("Error al eliminar el archivo") from e
   

def validar_ruta_documento(nombre: str) -> Path:

   patron=r"^[a-zA-Z0-9_-]+\.(txt|pdf)$"

   sufijo = Path(nombre).suffix
   if sufijo and sufijo not in EXTENSIONES_PERMITIDAS:
      raise ExtensionNoPermitidaError("Extensión no permitida")

   if not re.fullmatch(patron,nombre):
      raise ValueError("Formato del nombre no valido")
   
   RUTA_GUARDADO=DOCUMENTS_DIR.resolve()
   archivo_sin_resolver=RUTA_GUARDADO/nombre

   if archivo_sin_resolver.is_symlink(): # preguntamos si es un enlace simbolico para no comprometer .env
        raise ValueError("No se permiten enlaces simbólicos")

    # Resolver la ruta real y verificar que no escape del directorio base
   archivo = archivo_sin_resolver.resolve()

   if not archivo.is_relative_to(RUTA_GUARDADO):
        raise ValueError("Accediendo fuera del directorio permitido")

   if archivo.is_dir():
      raise ValueError("La ruta no corresponde a un archivo")
   
   return archivo


def guardar_archivo_service(nombre: str, contenido: bytes) -> None:

   archivo =validar_ruta_documento(nombre)

   if len(contenido) == 0:
      raise ValueError("El archivo está vacio")

   if len(contenido) > MAX_FILE_SIZE:
      raise ArchivoDemasiadoGrandeError("El archivo supera los 10 MB")

   if archivo.suffix == ".txt":
      try:
         contenido.decode("utf-8")
      except UnicodeDecodeError as e:
         raise ValueError("El archivo .txt no es utf-8 valido") from e

   if archivo.suffix == ".pdf":
      if not contenido.startswith(b"%PDF-"):
         raise ValueError("Firma de archivo PDF no valida")

   try:
        with archivo.open("xb") as fichero:
            fichero.write(contenido)
            logger.info("Archivo subido")
   except FileExistsError as e:
        raise FileExistsError("El archivo ya existe") from e
   except OSError as e:
        logger.exception("Error inesperado de disco al procesar '%s'", nombre)
        raise OSError("Error al guardar el archivo") from e

   