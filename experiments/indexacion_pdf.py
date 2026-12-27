
from app.services.vector_store import buscar_semanticamente, indexar_pdf, obtener_coleccion
from experiments.chroma_chunks import generar_embedding_simulado, llamadas



def main() -> None:

    coleccion=obtener_coleccion()


    indexar_pdf(nombre="guia.pdf",coleccion=coleccion,generador=generar_embedding_simulado)

    indexar_pdf(nombre="contenedores.pdf",coleccion=coleccion,generador=generar_embedding_simulado)

    print(f"NUMERO DE REGISTROS ALMACENADOS: {coleccion.count()}")
    print("")
    

    resultado_busqueda=buscar_semanticamente(coleccion=coleccion,pregunta="¿Qué ejecuta el bytecode de Java?",
                                            generador=generar_embedding_simulado,k=1)

    print("PREGUNTA : ¿Qué ejecuta el bytecode de Java?")

    print("____RESULTADO BUSQUEDA____\n \n")
    
    
    for resultado in resultado_busqueda:
        print(f"DOCUMENTO: {resultado["documento"]}\n TEXTO: {resultado["texto"]} \n ID: {resultado["chunk_id"]}")
        print(f"PAGINA: {resultado["pagina"]} \n DISTANCIA: {resultado["distancia"]}")

    print(f"Embeddings de documentos: {llamadas['documentos']}")
    print(f"Embeddings de preguntas: {llamadas['preguntas']}")


    

if __name__ == "__main__":
    main()



    ...