from pathlib import Path
import re

BASE_DIR = Path(__file__).resolve().parent.parent
DOCUMENTS_DIR = BASE_DIR / "documents"
MAX_FILE_SIZE = 10 * 1024 * 1024

class ExtensionNoPermitidaError(ValueError):
    pass


class ArchivoDemasiadoGrandeError(ValueError):
    pass

def listar_documento() -> list[str]:

    lista_documentos= []

    for documento in DOCUMENTS_DIR.iterdir():

        if documento.is_file() and not documento.is_symlink() and documento.suffix == ".txt":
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
  except OSError as e:
    # OSError engloba errores de lectura/permisos (reemplaza al antiguo IOError)
    raise OSError(f"No se pudo leer el documento '{nombre}': {e}") from e


def buscar_palabra(palabra : str):

    lista_documentos_con_palabras=[]
    for documento in listar_documento():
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
   except FileExistsError as e:
      raise FileExistsError("El archivo ya existe") from e
   except OSError as e:
      raise OSError("Error al guardar") from e
   


def eliminar_documento_service(nombre: str) -> None:
   
   archivo=validar_ruta_documento(nombre)

   if archivo.suffix != ".txt":
      raise ValueError("Esta operación solo admite archivos .txt")

   try:
      archivo.unlink()
   except FileNotFoundError as e:
      raise FileNotFoundError("El nombre del archivo no existe") from e
   except OSError as e:
      raise OSError("Error al eliminar el archivo") from e
   

def validar_ruta_documento(nombre: str) -> Path:

   patron=r"^[a-zA-Z0-9_-]+\.(txt|pdf)$"

   sufijo = Path(nombre).suffix
   if sufijo and sufijo not in (".txt", ".pdf"):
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
   except FileExistsError as e:
        raise FileExistsError("El archivo ya existe") from e
   except OSError as e:
        raise OSError("Error al guardar el archivo") from e

   