import os

from dotenv import load_dotenv

load_dotenv()

apikey= os.getenv("GEMINI_API_KEY")
model_ai=os.getenv("GEMINI_MODEL")

if not apikey and not model_ai:
    raise ValueError("No existe")
else:
    print("APIKEY Y MODELO CARGADOS")




from google import genai

client= genai.Client(api_key=apikey)

prompt=""

while prompt.strip().lower()!="salir":

    prompt=str(input("Dime tu pregunta a la IA de Gemini"))

    if prompt.strip().lower() == "salir":
        break

    interaccion= client.interactions.create(
        model=model_ai,
        input=prompt
    )

    print(interaccion.output_text, end="\n")

    print("TOKENS")

    print(interaccion.usage)