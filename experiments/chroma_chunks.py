from app.schemas import Chunk
from experiments.datos_prueba import chunks_de_prueba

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

def main()->None:
    chunks=chunks_de_prueba()
    elementos = preparar_documentos(chunks, generar_embedding_simulado)

    for elemento in elementos:
        chunk = elemento["chunk"]
        print(
            f"{chunk.chunk_id:<12} | {chunk.documento:<6} | "
            f"Página {chunk.pagina} | {elemento['embedding']}"
        )

    print()
    print(f"Embeddings de documentos: {llamadas['documentos']}")
    print(f"Embeddings de preguntas: {llamadas['preguntas']}")

if __name__ == "__main__":
    main()

    


    