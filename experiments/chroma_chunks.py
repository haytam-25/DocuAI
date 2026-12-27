import math
from pathlib import Path

import chromadb

from app.schemas import Chunk
from experiments.datos_prueba import chunks_de_prueba
from experiments.similitud import similitud_coseno
BASE_DIR=Path(__file__).resolve().parent.parent

cliente= chromadb.PersistentClient(
        path=str(BASE_DIR/"chroma_data")
)

llamadas = {"documentos": 0, "preguntas": 0}

def generar_embedding_simulado(
    texto: str,
    es_pregunta: bool = False,
    llamadass=llamadas
) -> list[float]:

    if es_pregunta:
        llamadass["preguntas"] += 1
    else:
        llamadass["documentos"] += 1

    texto = texto.lower()

    if "docker" in texto.lower():
        return [1.0, 0.0, 0.0]
    if "java" in texto.lower():
        return [0.0, 1.0, 0.0]
    if "linux" in texto.lower():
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

def recuperar_chunks(coleccion) -> list[dict]:

    chunks=chunks_de_prueba()
    lista_chunks_dict=[]
    validar_coleccion(coleccion)
    
    print(f"REGISTROS ALMACENADOS: {coleccion.count()}")

    
    chunks_originales = {}
    
    for chunk in chunks:
        chunks_originales[chunk.chunk_id] = chunk

    resultados = coleccion.get(
        ids=list(chunks_originales.keys()),
        include=["documents", "metadatas", "embeddings"]
    )

    ids_esperados = set(chunks_originales.keys())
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
        original = chunks_originales[id_chunk]

        if texto != original.texto:
            raise ValueError(
                f"El texto de {id_chunk} no coincide con el original"
            )
        if metadato["documento"] != original.documento:
            raise ValueError(
                f"El documento de {id_chunk} no coincide con el original"
            )

        if metadato["pagina"] != original.pagina:
            raise ValueError(
                f"La página de {id_chunk} no coincide con la original"
            )
        vector_lista=vector.tolist()

        print(
            f"{id_chunk:<12} | {metadato['documento']:<6} | "
            f"Página {metadato['pagina']} | {vector_lista}"
        )
        objeto_chunk=Chunk(documento=metadato['documento'],pagina=metadato['pagina'],chunk_id=id_chunk,texto=texto)
    
        objeto_final={
            "chunk": objeto_chunk,
            "embedding": vector_lista
        }

        lista_chunks_dict.append(objeto_final)

    return lista_chunks_dict


def buscar_en_memoria(
    vector_pregunta: list[float],
    documentos: list[dict],
    k: int  
) -> list[dict]:
    
    if not isinstance(vector_pregunta, list) or not all(isinstance(x,float) for x in vector_pregunta):
        raise ValueError("Vector pregunta no es el tipo de dato esperado")

    if type(k) is not int or k <= 0:
         raise ValueError("K no puede ser menor a 1")
        
    if not documentos:
        return []
    
    soluciones=[]

    for documento in documentos:
        embedding_doc=documento["embedding"]
        chunk_objeto=documento["chunk"]

        puntuacion=similitud_coseno(embedding_doc,vector_pregunta)

        resultado={
            "chunk_id": chunk_objeto.chunk_id,
            "documento": chunk_objeto.documento,
            "pagina": chunk_objeto.pagina,
            "texto": chunk_objeto.texto,
            "puntuacion": puntuacion
        }

        soluciones.append(resultado)

    soluciones_ordenadas=sorted(
            soluciones,
            key=lambda solucion: solucion["puntuacion"],
            reverse=True
    )

    return soluciones_ordenadas[:k]

def buscar_en_chroma(
    coleccion,
    vector_pregunta: list[float],
    k: int
) -> list[dict]:

    validar_coleccion(coleccion)

    if not isinstance(vector_pregunta, list) or not all(isinstance(x,float) for x in vector_pregunta):
        raise ValueError("Vector pregunta no es el tipo de dato esperado")


    if type(k) is not int or k <= 0:
        raise ValueError("K no puede ser menor a 1")

    
    print("")

    resultados = coleccion.query(
        query_embeddings=[vector_pregunta],
        ids=["java-chunk", "linux-chunk", "docker-chunk"],
        n_results=k,
        include=["documents", "metadatas", "distances"],
    )

    solucion=[]

    for id, texto, metadato, distancia in zip(
            resultados["ids"][0],
            resultados["documents"][0],
            resultados["metadatas"][0],
            resultados["distances"][0],
    ):
        objeto_chunk={
            "chunk_id": id,
            "documento": metadato['documento'],
            "pagina": metadato['pagina'],
            "texto": texto,
            "distancia": distancia
        }
        solucion.append(objeto_chunk)

        
    return solucion 

def comparar_resultados(
    referencia: list[dict],
    resultados_chroma: list[dict],
    k: int
) -> None:
    
    assert 1 <= k <= len(referencia)
    assert len(resultados_chroma) == k

    # comprobar orden
    similitudes = [
        resultado["puntuacion"]
        for resultado in referencia
    ]

    distancias = [
        resultado["distancia"]
        for resultado in resultados_chroma
    ]

    assert similitudes == sorted(similitudes, reverse=True)
    assert distancias == sorted(distancias)

    # 3. Crear diccionario de referencia por ID
    memoria_por_id = {
        resultado["chunk_id"]: resultado
        for resultado in referencia
    }

    # 4. Obtener identificadores de Chroma
    ids_chroma = {
        resultado["chunk_id"]
        for resultado in resultados_chroma
    }

    # 5. Comprobar duplicados
    assert len(memoria_por_id) == len(referencia)
    assert len(ids_chroma) == k

    # 6. Calcular el cutoff
    corte = referencia[k - 1]["puntuacion"]

    obligatorios = set()
    empatados = set()

    corte=referencia[k-1]["puntuacion"]

    for resultado in referencia:
        puntuacion=resultado["puntuacion"]
        chunk_id=resultado["chunk_id"]

        if math.isclose(puntuacion,corte, abs_tol=1e-6):
            empatados.add(chunk_id)
        elif puntuacion>corte:
            obligatorios.add(chunk_id)

    # 8. Comprobar los documentos recuperados
    assert obligatorios.issubset(ids_chroma)
    assert ids_chroma.issubset(obligatorios | empatados)

    # 9. Comparar contenido y puntuaciones
    for chroma in resultados_chroma:
        chunk_id = chroma["chunk_id"]

        memoria = memoria_por_id[chunk_id]

        assert memoria["documento"] == chroma["documento"]
        assert memoria["pagina"] == chroma["pagina"]
        assert memoria["texto"] == chroma["texto"]

        similitud = memoria["puntuacion"]
        distancia = chroma["distancia"]

        assert math.isclose(
            similitud,
            1 - distancia,
            abs_tol=1e-6
        )

        print(
            f"{memoria['documento']} | "
            f"Similitud: {similitud} | "
            f"Distancia: {distancia} | OK"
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

        #PLANTEAMOS PREGUNTA
        k=3

        lista_chunks=recuperar_chunks(coleccion)
        pregunta = "¿Qué necesito para ejecutar código Java?"
        vector_pregunta=generar_embedding_simulado(texto=pregunta,es_pregunta=True)

        resultados_memoria = buscar_en_memoria(vector_pregunta, lista_chunks, k)
        resultados_chroma = buscar_en_chroma(coleccion, vector_pregunta, k)

        # comprobar que sea java
        assert resultados_memoria[0]["chunk_id"] == "java-chunk"
        assert resultados_chroma[0]["chunk_id"] == "java-chunk"

        # comprobar que salen en orden 
        similitudes = [
            resultado["puntuacion"]
            for resultado in resultados_memoria
        ]
        assert similitudes == sorted(similitudes, reverse=True)

        distancias = [
            resultado["distancia"]
            for resultado in resultados_chroma
        ]
        assert distancias == sorted(distancias)

        # controlar duplicados
        ids_memoria = [
            resultado["chunk_id"]
            for resultado in resultados_memoria
        ]

        ids_chroma = [
            resultado["chunk_id"]
            for resultado in resultados_chroma
        ]

        assert len(ids_memoria) == len(set(ids_memoria))
        assert len(ids_chroma) == len(set(ids_chroma))

        assert set(ids_memoria) == set(ids_chroma)


        chroma_por_id = {}

        for resultado in resultados_chroma:
            chroma_por_id[resultado["chunk_id"]] = resultado

        assert len(resultados_memoria) == len(resultados_chroma) == k

        for memoria in resultados_memoria:
            chunk_id = memoria["chunk_id"]

            assert chunk_id in chroma_por_id

            chroma = chroma_por_id[chunk_id]

            assert memoria["documento"] == chroma["documento"]
            assert memoria["pagina"] == chroma["pagina"]
            assert memoria["texto"] == chroma["texto"]

            similitud = memoria["puntuacion"]
            distancia = chroma["distancia"]

            assert math.isclose(similitud, 1 - distancia, abs_tol=1e-6)

            print(
                f"{memoria['documento']} | "
                f"Similitud: {similitud} | "
                f"Distancia: {distancia} | OK"
            )
        

        print("") 

        print(f"Embeddings de documentos: {llamadas['documentos']}")
        print(f"Embeddings de preguntas: {llamadas['preguntas']}")



if __name__ == "__main__":
    main()

    


    