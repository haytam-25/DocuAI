from pathlib import Path

import chromadb

from app.schemas import Chunk
from experiments.datos_prueba import chunks_de_prueba
BASE_DIR=Path(__file__).resolve().parent.parent

cliente= chromadb.PersistentClient(
        path=str(BASE_DIR/"chroma_data")
)

llamadas = {"documentos": 0, "preguntas": 0}

def generar_embedding_simulado(
    texto: str,
    es_pregunta: bool = False
) -> list[float]:

    if es_pregunta:
        llamadas["preguntas"] += 1
    else:
        llamadas["documentos"] += 1

    texto = texto.lower()

    if "docker" in texto:
        return [1.0, 0.0, 0.0]
    if "java" in texto:
        return [0.0, 1.0, 0.0]
    if "linux" in texto:
        return [0.0, 0.0, 1.0]

    raise ValueError(f"No hay embedding simulado para: {texto}")

def preparar_documentos(
    chunks: list[Chunk],
    generador
) -> list[dict]:

    lista_vectores_chunks_documentos=[]

    for chunk in chunks:
    
            vector=generador(chunk.texto)      
            embedding={
                "chunk": chunk,
                "embedding": vector
            }
            lista_vectores_chunks_documentos.append(embedding)
    return lista_vectores_chunks_documentos



def obtener_coleccion():
    
    metadatos={"modelo": "simulado", "dimension": 3, "version": "v1"}
    
    coleccion=cliente.get_or_create_collection(
        name="docuai_chunks_simulados",
        embedding_function=None,
        configuration={
            "hnsw": {"space": "cosine"}
        }, 
        metadata=metadatos
    )

    validar_coleccion(coleccion)

    return coleccion

def validar_coleccion(coleccion) -> None:
    metadatos={"modelo": "simulado", "dimension": 3, "version": "v1"}
    if coleccion.configuration["hnsw"]["space"] != "cosine":
        raise ValueError("La coleccion no usa la metrica cosine")
    if coleccion.metadata != metadatos:
        raise ValueError("La coleccion no usa los metadatos correctos")

def guardar_chunks(
    coleccion,
    elementos: list[dict]
) -> None:

    ids=[]
    documentos = []
    embeddings = []
    metadatos = []

    for elemento in elementos:
        chunk = elemento["chunk"]

        ids.append(chunk.chunk_id)
        documentos.append(chunk.texto)
        embeddings.append(elemento["embedding"])
        metadatos.append({"documento": chunk.documento, "pagina": chunk.pagina})

    coleccion.add(
        ids=ids,
        embeddings=embeddings,
        documents=documentos,
        metadatas=metadatos
    )

def recuperar_chunks(coleccion, chunks:list[Chunk]) -> None:

    print(f"REGISTROS ALMACENADOS: {coleccion.count()}")

    textos_originales = {}

    for chunk in chunks:
        textos_originales[chunk.chunk_id] = chunk.texto

    resultados = coleccion.get(
        ids=list(textos_originales.keys()),
        include=["documents", "metadatas", "embeddings"]
    )

    ids_esperados = set(textos_originales.keys())
    ids_recibidos = set(resultados["ids"])

    ids_faltantes = ids_esperados - ids_recibidos

    if ids_faltantes:
        raise ValueError(
            f"Faltan los siguientes chunks: {ids_faltantes}"
        )

    for id_chunk, texto, metadato, vector in zip(
        resultados["ids"],
        resultados["documents"],
        resultados["metadatas"],
        resultados["embeddings"],
    ):
        if texto != textos_originales[id_chunk]:
            raise ValueError(
                f"El texto de {id_chunk} no coincide con el original"
            )

        print(
            f"{id_chunk:<12} | {metadato['documento']:<6} | "
            f"Página {metadato['pagina']} | {vector.tolist()}"
        )


def main()->None:
    CARGAR=False
    chunks=chunks_de_prueba()
    
    if CARGAR:
        coleccion=obtener_coleccion()

        elementos = preparar_documentos(chunks, generar_embedding_simulado)
        
        print(f"REGISTROS ANTES: {coleccion.count()}")
        guardar_chunks(coleccion, elementos)

        print(f"REGISTROS DESPUES: {coleccion.count()}")

        print("")
        print(f"Embeddings de documentos: {llamadas['documentos']}")
        print(f"Embeddings de preguntas: {llamadas['preguntas']}")

    else:
        coleccion=cliente.get_collection(
            name="docuai_chunks_simulados",
            embedding_function=None,
        )
        
        validar_coleccion(coleccion)

        recuperar_chunks(coleccion,chunks)
        
        print("") 

        print(f"Embeddings de documentos: {llamadas['documentos']}")
        print(f"Embeddings de preguntas: {llamadas['preguntas']}")



if __name__ == "__main__":
    main()

    


    