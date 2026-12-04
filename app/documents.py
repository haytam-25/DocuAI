from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ruta = BASE_DIR / "documents"

def listar_documentos() -> list:

    lista_documentos= []

    for documemtos in ruta.iterdir():

        if(documemtos.is_file() and documemtos.suffix == ".txt" ):
            lista_documentos.append(documemtos.name)
    return lista_documentos

def leer_documento(nombre: str) -> str:
  archivo = (ruta / nombre).resolve()

  try:
    return archivo.read_text(encoding="utf-8")
  except FileNotFoundError as e:
    # Relanzamos la excepción con un mensaje descriptivo (similar a throw new ... en Java)
    raise FileNotFoundError(
        f"El documento '{nombre}' no existe en {ruta}"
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
    for documento in listar_documentos():
        contenido_documento=leer_documento(documento)
        if(palabra.lower() in contenido_documento.lower()):
            lista_documentos_con_palabras.append(documento.name)

    return lista_documentos_con_palabras