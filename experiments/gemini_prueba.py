import os

from dotenv import load_dotenv
from app.config import GEMINI_API_KEY, GEMINI_MODEL

if not GEMINI_API_KEY or not GEMINI_MODEL:
    raise ValueError("No existe")
else:
    print("APIKEY Y MODELO CARGADOS")




from google import genai

client= genai.Client(api_key=GEMINI_API_KEY)

prompt=""

while prompt.strip().lower()!="salir":

    prompt=str(input("Dime tu pregunta a la IA de Gemini"))

    if prompt.strip().lower() == "salir":
        break

    interaccion= client.interactions.create(
        model=GEMINI_MODEL,
        input=prompt
    )

    print(interaccion.output_text, end="\n")

    print("TOKENS")

    print(interaccion.usage)