from google import genai
from app.config import GEMINI_API_KEY,GEMINI_EMBEDDING_MODEL
from app.services.documents import leer_documento

# PARTE A

cliente= genai.Client(api_key=GEMINI_API_KEY)

def main()-> None:


    textoo= "Los contenedores permiten aislar los procesos de cada aplicación."

    resultado= cliente.models.embed_content(
        model=GEMINI_EMBEDDING_MODEL,
        contents=f"title: none | text: {textoo}"
    )
    if not resultado.embeddings or not resultado.embeddings[0].values:
        raise ValueError("Error al generar el embedding")

    print(f"Modelo utilizado: {GEMINI_EMBEDDING_MODEL}")

    print("Tipo de respuesta: "+ str(type(resultado).__name__) )

    print("Numero de embeddings: ", len(resultado.embeddings))

    tipovect=resultado.embeddings[0].values

    print("Tipo del vector: ", str(type(tipovect).__name__))

    tipocomponente=str(type(resultado.embeddings[0].values[0]).__name__)

    print(f"Tipo de cada componente: {tipocomponente}")

    print("Dimensiones: ", str (len(resultado.embeddings[0].values)))

    print("Primeros 5 valores: ",str(resultado.embeddings[0].values[:5]))

    # PARTE B

    def generar_embedding(texto: str) -> list[float]:
        respuesta=cliente.models.embed_content(
            model=GEMINI_EMBEDDING_MODEL,
            contents=f"title: none | text: {texto}"
    )
        
        if not respuesta.embeddings or not respuesta.embeddings[0].values:
            raise ValueError("Error al generar el embedding")
        return respuesta.embeddings[0].values




    lista_textos=["docker.txt","java.txt","linux.txt"]

    objetos_embeddings=list()

    try:
        for documento in lista_textos:
            texto_leido=leer_documento(documento)
            embedding=generar_embedding(texto_leido)

            if not all(isinstance(valor, (int, float)) for valor in embedding):
                raise ValueError(f"{documento}: el embedding contiene valores no validos")

            if objetos_embeddings and len(embedding) != len(objetos_embeddings[0]["embedding"]):
                raise ValueError(f"{documento}: la dimension del embedding es distinta")
                    
            mapa={
                "documento": documento,
                "texto": texto_leido,
                "embedding": embedding
            }

            objetos_embeddings.append(mapa)

        for r in objetos_embeddings:
            print(f"{r['documento']}: {len(r['embedding'])} dimensiones, "
                f"primeros 5 valores: {r['embedding'][:5]}")
    except (ValueError, RuntimeError) as e:
        raise RuntimeError(f"Error generando embeddings : {e}") from e

if __name__ == "__main__":
    main()    

