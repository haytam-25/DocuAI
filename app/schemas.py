from typing import Annotated

from pydantic import BaseModel,Field, StringConstraints,field_validator

class DocumentCreate(BaseModel):
    nombre: str = Field(min_length=5, max_length=100)
    contenido: str = Field(min_length=1, max_length=50000)

    @field_validator("nombre", "contenido")
    @classmethod
    def validar(cls, valor):

        if not valor.strip():
            raise ValueError("Los campos no pueden estar vacíos")

        return valor

class DocumentResponse(BaseModel):
    nombre: str 
    contenido: str


class DocumentUploadResponse(BaseModel):
    nombre: str
    tamaño: int

# esto hace que solo se permita este tipo de valores

Pregunta = Annotated[ 
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=2000
    )
]

class AIRequest(BaseModel):
    pregunta:Pregunta
    contexto:str | None = Field(default=None, max_length=10000)

class AIResponse(BaseModel):
    respuesta:str
    pregunta:str


class PaginaDocumento(BaseModel):
    documento: str = Field(min_length=1)
    pagina:int = Field(ge=1)
    texto:str =Field(min_length=1)


class Chunk (BaseModel):
    documento:str = Field(min_length=1)
    pagina:int = Field(ge=1)
    chunk_id:str
    texto:str =Field(min_length=1)