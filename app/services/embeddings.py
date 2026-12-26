from google import genai
from app.config import GEMINI_API_KEY, GEMINI_EMBEDDING_MODEL




def generar_embedding(
    texto: str,
    es_pregunta: bool = False
) -> list[float]:
    
    cliente=genai.Client(api_key=GEMINI_API_KEY)
    
    if es_pregunta:
        content=f"task: question answering | query: {texto}"
    else:
        content=f"title: none | text: {texto}"

    respuesta=cliente.models.embed_content(
        model=GEMINI_EMBEDDING_MODEL,
        contents=content
    )
    
    if not respuesta.embeddings or not respuesta.embeddings[0].values:
        raise ValueError("La respuesta no contiene un vector valido")
    return respuesta.embeddings[0].values