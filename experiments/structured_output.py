from pydantic import BaseModel
from google import genai
from app.config import GEMINI_API_KEY, GEMINI_MODEL

class Producto(BaseModel):
    nombre:str
    precio:float
    pulgadas:int
    tecnologia:str



cliente=genai.Client(api_key=GEMINI_API_KEY)
entrada="El monitor Samsung cuesta 239 euros,tiene 27 pulgadas y utiliza tecnología OLED."


interaction=cliente.interactions.create(
    model=GEMINI_MODEL,
    input=entrada,
    store=False,
    response_format={
        "type": "text",
        "mime_type": "application/json",
        "schema_": Producto.model_json_schema()
    }
)

objetorespuesta=Producto.model_validate_json(
    interaction.output_text
)

print(f"Nombre: {objetorespuesta.nombre}")
print(f"Precio: {objetorespuesta.precio}")
print(f"Pulgadas: {objetorespuesta.pulgadas}")
print(f"Tecnologia: {objetorespuesta.tecnologia}")
