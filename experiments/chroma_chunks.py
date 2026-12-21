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
    if coleccion.configuration["hnsw"]["space"] != "cosine":
        raise ValueError("La colección no usa la metrica cosine")

    if coleccion.metadata != metadatos:
        raise ValueError(f"Metadatos incompatibles: {coleccion.metadata}")

    return coleccion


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

def recuperar_chunks(coleccion) -> None:

    print(f"Numero registros: {coleccion.count()}")

    print("REGISTROS: ")
    print(coleccion.get(ids=["docker-chunk", "java-chunk", "linux-chunk"], include=["documents", "metadatas","embeddings"]))

    print(f"Metadata coleccion: {coleccion.metadata}")

    print(f"Configuracion coleccion: {coleccion.configuration}")


def main()->None:
    CARGAR=False
    chunks=chunks_de_prueba()
    
    if CARGAR:
        elementos = preparar_documentos(chunks, generar_embedding_simulado)
        coleccion=obtener_coleccion()
        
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
        if coleccion.configuration["hnsw"]["space"] != "cosine":
                raise ValueError("La colección no usa la metrica cosine")
        print(f"REGISTROS ALMACENADOS: {coleccion.count()}")
        print("")

        resultados=coleccion.get(ids=["docker-chunk", "java-chunk", "linux-chunk"],
                                include=["documents", "metadatas","embeddings"]
        )

        textos_originales = {}
        for chunk in chunks:
            textos_originales[chunk.chunk_id] = chunk.texto

        for id_chunk, texto, metadato, vector in zip(
            resultados["ids"],
            resultados["documents"],
            resultados["metadatas"],
            resultados["embeddings"],
        ):
            if texto != textos_originales[id_chunk]:
                raise ValueError(f"El texto de {id_chunk} no coincide con el original")

            print(
                f"{id_chunk:<12} | {metadato['documento']:<6} | "
                f"Página {metadato['pagina']} | {vector.tolist()}"
            )
        
        print("") 

        print(f"Embeddings de documentos: {llamadas['documentos']}")
        print(f"Embeddings de preguntas: {llamadas['preguntas']}")



if __name__ == "__main__":
    main()

    


    