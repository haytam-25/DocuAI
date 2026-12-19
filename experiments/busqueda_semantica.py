from app.schemas import Chunk
from google import genai
from app.config import GEMINI_API_KEY, GEMINI_EMBEDDING_MODEL
from experiments.similitud import similitud_coseno

cliente=genai.Client(api_key=GEMINI_API_KEY)



def main()->None:
     
    DOCKER=Chunk(documento="Docker",pagina=1,chunk_id="docker-chunk",texto="Los contenedores de Docker separan los procesos de cada aplicación.")
    JAVA=Chunk(documento="Java",pagina=1,chunk_id="java-chunk",texto="La JVM ejecuta el bytecode de Java.")
    LINUX=Chunk(documento="Linux", pagina=1, chunk_id="linux-chunk", texto="El kernel de Linux gestiona la memoria y los procesos.")
    listaChunks=[DOCKER,JAVA,LINUX]

    lista_vectores=[]

    for chunk in listaChunks:

        vector=generar_embedding(chunk.texto)      
        embedding={
            "chunk": chunk,
            "embedding": vector
        }
        lista_vectores.append(embedding)

    print(buscar_semanticamente(pregunta="¿Cómo ejecuto aplicaciones en entornos aislados?",documentos=lista_vectores,k=1))
    print(buscar_semanticamente(pregunta="¿Qué necesito para ejecutar código Java?",documentos=lista_vectores,k=1))
    print(buscar_semanticamente(pregunta="¿Qué es el núcleo de un sistema operativo?",documentos=lista_vectores,k=1))
    print(buscar_semanticamente(pregunta="¿Cuál es la capital de Portugal?",documentos=lista_vectores,k=1))
   

def generar_embedding(texto: str,es_pregunta:bool=False) -> list[float]:

        if es_pregunta:
            content=f"task: question answering | query: {texto}"
        else:
            content=f"title: none | text: {texto}"

        respuesta=cliente.models.embed_content(
            model=GEMINI_EMBEDDING_MODEL,
            contents=content
        )
        
        if not respuesta.embeddings or not respuesta.embeddings[0].values:
            raise ValueError("Error al generar el embedding")
        return respuesta.embeddings[0].values






def buscar_semanticamente(
    pregunta: str,
    documentos: list[dict],
    k: int = 2
) -> list[dict]:

    if type(k) is not int or k <= 0:
         raise ValueError("K no puede ser menor a 1")
    if not pregunta.strip():
         raise ValueError("La pregunta no puede estar vacia")
    if not documentos:
         return []

    embedding_pregunta=generar_embedding(pregunta,es_pregunta=True)

    soluciones=[]

    for documento in documentos:
        embedding_doc=documento["embedding"]
        chunk_objeto=documento["chunk"]

        puntuacion=similitud_coseno(embedding_doc,embedding_pregunta)

        resultado={
            "documento": chunk_objeto.documento,
            "pagina": chunk_objeto.pagina,
            "chunk_id": chunk_objeto.chunk_id,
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


if __name__ == "__main__":
    main() 


         
         

