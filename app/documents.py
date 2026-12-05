from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DOCUMENTS_DIR = BASE_DIR / "documents"

def listar_documento() -> list[str]:

    lista_documentos= []

    for documemtos in DOCUMENTS_DIR.iterdir():

        if(documemtos.is_file() and documemtos.suffix == ".txt" ):
            lista_documentos.append(documemtos.name)
    return lista_documentos

def leer_documento(nombre: str) -> str:
  archivo = (DOCUMENTS_DIR / nombre).resolve()

  lista= listar_documento()
  
  if (
      nombre not in lista
      or archivo.suffix != ".txt"
      or not archivo.is_relative_to(DOCUMENTS_DIR.resolve())
  ):
     raise ValueError(f"Documento no permitido: {nombre}")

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

    # for documento in ruta.iterdir():
    #     if(documento.exists() and documento.is_file() and documento.name == nombre):
    #         return documento.read_text()
    # return "EL NOMBRE DEL DOCUMENTO NO EXISTE"


def buscar_palabra(palabra : str):

    lista_documentos_con_palabras=[]
    for documento in listar_documento():
        contenido_documento=leer_documento(documento)
        if(palabra.lower() in contenido_documento.lower()):
            lista_documentos_con_palabras.append(documento)

    return lista_documentos_con_palabras