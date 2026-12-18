from google import genai
from app.config import GEMINI_API_KEY,GEMINI_EMBEDDING_MODEL

cliente= genai.Client(api_key=GEMINI_API_KEY)

texto= "Los contenedores permiten aislar los procesos de cada aplicación."

resultado= cliente.models.embed_content(
    model=GEMINI_EMBEDDING_MODEL,
    contents=f"title: none | text: {texto}"
)
if not resultado.embeddings or not resultado.embeddings[0].values:
    raise ValueError("Error al generar el embedding")

print(f"Modelo utilizado: {GEMINI_EMBEDDING_MODEL}")

print("Tipo de respuesta: "+ str(type(resultado))[27:-2] )

print("Numero de embeddings: ", len(resultado.embeddings))

tipovect=resultado.embeddings[0].values

print("Tipo del vector: ", str(type(tipovect))[8:-2])

tipocomponente=str(type(resultado.embeddings[0].values[0]))[8:-2]

print(f"Tipo de cada componente: {tipocomponente}")

print("Dimensiones: ", str (len(resultado.embeddings[0].values)))

print("Primeros 5 valores: ",str(resultado.embeddings[0].values[:5]))

