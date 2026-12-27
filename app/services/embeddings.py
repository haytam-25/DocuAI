from functools import cache

from google import genai
from app.config import GEMINI_API_KEY, GEMINI_EMBEDDING_MODEL

@cache
def obtener_cliente():
    return genai.Client(api_key=GEMINI_API_KEY)

def generar_embedding(
    texto: str,
    es_pregunta: bool = False
) -> list[float]:

    if not texto.strip():
        raise ValueError("El texto no puede estar vacío")

    
    cliente=obtener_cliente()
    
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