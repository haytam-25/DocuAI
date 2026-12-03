from pathlib import Path

def listar_documentos():
    ruta=Path("../documents")

    listadocumentos= []

    for documemtos in ruta.iterdir():

        if(documemtos.is_file() and documemtos.suffix == ".txt" ):
            listadocumentos.append(documemtos.name)
    return listadocumentos

def leer_documento(nombre):
    ruta=Path("../documents")

    for documento in ruta.iterdir():
        if(documento.exists() and documento.is_file() and documento.name == nombre):
            return documento.read_text()
    return "EL NOMBRE DEL DOCUMENTO NO EXISTE"

