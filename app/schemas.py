from pydantic import BaseModel,Field,field_validator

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
