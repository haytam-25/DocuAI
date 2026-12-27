from pathlib import Path

import chromadb
from app.services.chunking import crear_chunks
from app.services.pdf import extraer_texto_pdf

def obtener_coleccion():

    BASE_DIR=Path(__file__).resolve().parent.parent.parent

    cliente= chromadb.PersistentClient(
            path=str(BASE_DIR/"chroma_data")
    )

    metadatos={"modelo": "simulado", "dimension": 3, "version": "v1"}

    coleccion=cliente.get_or_create_collection(
            name="docuai_pdfs_simulados_v1",
            embedding_function=None,
            configuration={
                "hnsw": {"space": "cosine"}
            }, 
            metadata=metadatos
    )
    if coleccion.configuration["hnsw"]["space"] != "cosine":
            raise ValueError("La coleccion no usa la metrica cosine")
    if coleccion.metadata != metadatos:
        raise ValueError("La coleccion no usa los metadatos correctos")
    
    return coleccion

def indexar_pdf(
    nombre: str,
    coleccion,
    generador
) -> None:

    lista_paginas_documento=extraer_texto_pdf(nombre)

    lista_chunks=crear_chunks(lista_paginas_documento)

    resultado = coleccion.get(
        where={"documento": nombre},
        include=["documents", "metadatas"]
    )

    chunks_coleccion={}
    for id_chunk,texto_chunk, metadatos in zip(
        resultado["ids"],
        resultado["documents"],
        resultado["metadatas"]
        ):

        objeto={
            "texto": texto_chunk,
            "documento": metadatos["documento"],
            "pagina": metadatos["pagina"]
        }
        chunks_coleccion[id_chunk]=objeto

    ids_upsert=[]
    documentos_upsert = []
    embeddings_upsert = []
    metadatos_upsert = []

    ids_actualizar_metadatos=[]
    metadatos_actualizar=[]

    ids_chunks_nuevos=[]

    def preparar_upsert(chunk, embedding):
        ids_upsert.append(chunk.chunk_id)
        embeddings_upsert.append(embedding)
        documentos_upsert.append(chunk.texto)
        metadatos_upsert.append({"documento": chunk.documento, "pagina": chunk.pagina})


    for chunk in lista_chunks:
        id_chunk_creado=chunk.chunk_id
        ids_chunks_nuevos.append(id_chunk_creado)

        texto_chunk_creado=chunk.texto

        if id_chunk_creado not in chunks_coleccion:
            embedding=generador(texto_chunk_creado)

            preparar_upsert(chunk, embedding)
            continue
        
        existente= chunks_coleccion[id_chunk_creado]

        if texto_chunk_creado != existente["texto"]:
            embedding=generador(texto_chunk_creado)

            preparar_upsert(chunk,embedding)
            continue
            
        if chunk.documento != existente["documento"] or chunk.pagina!= existente["pagina"]:

            ids_actualizar_metadatos.append(id_chunk_creado)
            metadato={"documento": chunk.documento, "pagina": chunk.pagina}
            metadatos_actualizar.append(metadato)

    if ids_upsert:
        coleccion.upsert(
            ids=ids_upsert,
            embeddings=embeddings_upsert,
            documents=documentos_upsert,
            metadatas=metadatos_upsert
        )
    if ids_actualizar_metadatos:
        coleccion.update(
            ids=ids_actualizar_metadatos,
            metadatas=metadatos_actualizar
        )


    ids_eliminar=set(chunks_coleccion.keys())-set(ids_chunks_nuevos)
    ids_eliminar=list(ids_eliminar)

    if ids_eliminar:
        coleccion.delete(
            ids=ids_eliminar
        )

def buscar_semanticamente(
    pregunta: str,
    coleccion,
    generador,
    k: int = 3
) -> list[dict]:

    if type(k) is not int or k <= 0:
        raise ValueError("K no puede ser menor a 1")
    if not pregunta.strip():
        raise ValueError("La pregunta no puede estar vacia")
    cantidad_registros=coleccion.count()
    if cantidad_registros <=0:
        return[]
    
    if cantidad_registros<k:
        k=cantidad_registros

    embedding_pregunta=generador(pregunta,True)

    resultados = coleccion.query(
            query_embeddings=[embedding_pregunta],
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

def eliminar_chunks_documento(
    nombre: str,
    coleccion
) -> None:

    coleccion.delete(
        where={"documento": nombre}
    )

    
    

    



        


             
             

    ...