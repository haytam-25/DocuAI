import chromadb
from pathlib import Path
from experiments.similitud import similitud_coseno

BASE_DIR=Path(__file__).resolve().parent.parent
CARGAR=False

def cargar_datos()->None:

    

    cliente= chromadb.PersistentClient(
        path=str(BASE_DIR/"chroma_data")
    )

    coleccion=cliente.get_or_create_collection(
        name="prueba_vectores_2d",
        embedding_function=None,
        configuration={
            "hnsw": {"space": "cosine"}
        }
    )
    
    print(f"Numero registros: {coleccion.count()}")

    coleccion.add(
        ids=["este","norte","oeste"],
        embeddings=[[1.0,0.0],[0.0,10.0],[-1.0,0.0]],
        documents=["Hacia el este","Hacia el norte","Hacia el oeste"],
        metadatas=[{"documento": "mapa.pdf", "pagina": 1},
                   {"documento": "mapa.pdf", "pagina": 2},
                   {"documento": "mapa.pdf", "pagina": 3}]
    )

    print(f"Metrica coleccion: {coleccion.configuration["hnsw"]["space"]}")
    print(f"Numero registros: {coleccion.count()}")
    print(coleccion.get(ids=["este"], include=["documents", "metadatas","embeddings"]))

def consultar_datos()->None:

    vector_prueba=[3.0, 4.0]

    cliente = chromadb.PersistentClient(path=str(BASE_DIR / "chroma_data"))

    coleccion_existente= cliente.get_collection(
        name="prueba_vectores_2d",
        embedding_function=None,
    )
    print(f"Numero registros: {coleccion_existente.count()}")

    resultado = coleccion_existente.query(
        query_embeddings=[vector_prueba],
        n_results=2,
        include=["documents", "metadatas", "distances"],
    )

    #PREDICCION SALDRIA NORTE PRIMERO POR TENER 10 Y ACERCARSE MAS AL 4 DE LA CONSULTA Y LUEGO ESTE POR EL 3 Y EL 1 DE ESTE

    print("")
    for id,texto,metadatas,distancia in zip(
        resultado["ids"][0],
        resultado["documents"][0],
        resultado["metadatas"][0],
        resultado["distances"][0],
    ):
        print(f"ID: {id} \n TEXTO: {texto}\n DOCUMENTO: {metadatas["documento"]}\n PAGINA: {metadatas["pagina"]}\n DISTANCIA: {distancia}\n")

    print("CON CALCULO SIMILITUD COSENO: ")

    con_norte= similitud_coseno(vector_prueba,[0.0,10.0])

    print(f"SIMILITUD CON NORTE: {con_norte} \n DISTANCIA SIMILIUD (1-similitud): {1-con_norte}")

    # print("INTENTO DE INSERTAR CON ADD: ")

    # coleccion_existente.add(
    #     ids=["este"],
    #     embeddings=[[10.0,0.0]],
    #     documents=["Hacia el este"],
    #     metadatas=[{"documento": "mapa.pdf", "pagina": 1}]
    # )
    
    # print(coleccion_existente.get(ids=["este"], include=["documents", "metadatas","embeddings"]))
    
    # print(f"Numero registros: {coleccion_existente.count()}")

    # coleccion_existente.upsert(
    #         ids=["este"],
    #         embeddings=[[10.0,0.0]],
    #         documents=["Hacia el este"],
    #         metadatas=[{"documento": "mapa.pdf", "pagina": 1}]
    # )

    # print(f"Numero registros: {coleccion_existente.count()}")

    # print(coleccion_existente.get(ids=["este"], include=["documents", "metadatas","embeddings"]))

def main() ->None:
    if CARGAR:
        cargar_datos()
    else:
        consultar_datos()

if __name__=="__main__":
    main()



