from app.config import GEMINI_API_KEY,GEMINI_MODEL, APP_NAME

from google import genai

from google.genai import errors

class GeminiServiceError(Exception):
    pass

client = genai.Client(api_key=GEMINI_API_KEY)


def saludar(nombre: str) -> str:
    return f"Hola, {nombre}"

def generar_respuesta(pregunta:str) -> str:

    try:

        interaction=client.interactions.create(
            model=GEMINI_MODEL,
            input=pregunta,
            store=False
        )

        respuesta = interaction.output_text

        if not respuesta or not respuesta.strip():
            raise GeminiServiceError("Error en la respuesta de la IA")
        
        return respuesta
    except GeminiServiceError :
        raise 
    except errors.APIError as e:
        raise GeminiServiceError(f"Error de la API ({e.code}): {e.message}") from e
    except Exception as e :
        raise GeminiServiceError(f"Ocurrio un error al consultar la IA: {e}") from e
    