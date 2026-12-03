from pathlib import Path

def listar_documentos():
    ruta=Path("../documents")

    listadocumentos= []

    for documemtos in ruta.iterdir():

        if(documemtos.is_file() and documemtos.suffix == ".txt" ):
            listadocumentos.append(documemtos.name)
    return listadocumentos

