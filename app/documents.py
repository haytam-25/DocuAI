from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ruta = BASE_DIR / "documents"

def listar_documentos():

    listadocumentos= []

    for documemtos in ruta.iterdir():

        if(documemtos.is_file() and documemtos.suffix == ".txt" ):
            listadocumentos.append(documemtos.name)
    return listadocumentos

def leer_documento(nombre):

    for documento in ruta.iterdir():
        if(documento.exists() and documento.is_file() and documento.name == nombre):
            return documento.read_text()
    return "EL NOMBRE DEL DOCUMENTO NO EXISTE"


def buscar_palabra(palabra):

    listadocumentosconpalabras=[]
    for documento in ruta.iterdir():
        contenidoDocumento=documento.read_text()
        contenidoDocumento.lower
        palabra.lower
        if(contenidoDocumento.__contains__(palabra)):
            listadocumentosconpalabras.append(documento.name)

    return listadocumentosconpalabras