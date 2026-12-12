from fastapi import APIRouter,HTTPException
from app.schemas import AIRequest,AIResponse
from app.services.ai import generar_respuesta,GeminiServiceError


router=APIRouter(
    prefix="/ai",
    tags=["Artificial Intelligence Docu AI"]
)


@router.post("/ask", response_model=AIResponse)
def ask_ai(peticion: AIRequest) ->AIResponse:

    try:
        respuesta = generar_respuesta(
            pregunta=peticion.pregunta,
            contexto=peticion.contexto
        )
        
        resultado = AIResponse(respuesta=respuesta,pregunta=peticion.pregunta)
        return resultado
    except ValueError as e:
        raise HTTPException(
            status_code=422,
            detail="Pregunta no valida"
        ) from e
    except GeminiServiceError as e :
        raise HTTPException(
            status_code=502,
            detail="Error en la respuesta de la IA"
        ) from e