from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ruta = BASE_DIR / "documents"

def listar_documentos():

    listadocumentos= []

    for documemtos in ruta.iterdir():

        if(documemtos.is_file() and documemtos.suffix == ".txt" ):
            listadocumentos.append(documemtos.name)
    return listadocumentos

def leer_documento(nombre: str) -> str:
  archivo = ruta / nombre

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
  except Exception as e:
     raise Exception(f"Ocurrio un error inesperado: {e}")


    # for documento in ruta.iterdir():
    #     if(documento.exists() and documento.is_file() and documento.name == nombre):
    #         return documento.read_text()
    # return "EL NOMBRE DEL DOCUMENTO NO EXISTE"


def buscar_palabra(palabra : str):

    listadocumentosconpalabras=[]
    for documento in ruta.iterdir():
        contenidoDocumento=documento.read_text()
        if(palabra.lower() in contenidoDocumento.lower()):
            listadocumentosconpalabras.append(documento.name)

    return listadocumentosconpalabras