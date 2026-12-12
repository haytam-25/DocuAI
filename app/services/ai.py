from app.config import GEMINI_API_KEY,GEMINI_MODEL, APP_NAME

from google import genai

from google.genai import errors

class GeminiServiceError(Exception):
    pass

SYSTEM_INSTRUCTION=f""" 
INSTRUCCIONES:
Te llamas {APP_NAME} y eres un asistente documental.
Siempre tienes que responder en español utilizando respuestas claras y concisas.
Si no tienes la informacion, no la inventes y avisa de que no la tienes.
No inventes datos
"""

client = genai.Client(api_key=GEMINI_API_KEY)


def generar_respuesta(pregunta:str ,contexto:str | None = None) -> str:

    try:
        if contexto and contexto.strip():
            prompt=f"""
                Responde a la pregunta basándote EXCLUSIVAMENTE en el siguiente contexto.
                Si el contexto es insuficiente o no contiene la respuesta,
                indica claramente que no hay información suficiente en el contexto y no inventes datos.
            Contexto: {contexto}
            Pregunta: {pregunta}
            """
        else:
            prompt = f"{pregunta}"

        interaction=client.interactions.create(
            model=GEMINI_MODEL,
            system_instruction=SYSTEM_INSTRUCTION,
            input=prompt,
            store=False,                 # esto hace que no recuerde lo anterior (no tenga memoroia)
            generation_config={
                "max_output_tokens": 1024
            }
        )

        respuesta = interaction.output_text

        if not respuesta or not respuesta.strip():
            raise GeminiServiceError("Error en la respuesta de la IA")
        
        return respuesta
    except errors.APIError as e:
        raise GeminiServiceError(f"Error de la API ({e.code})") from e
    except Exception as e :
        raise GeminiServiceError(f"Ocurrio un error al consultar la IA: {e}") from e





   