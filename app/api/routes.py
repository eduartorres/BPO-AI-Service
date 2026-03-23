import logging
from fastapi import APIRouter, HTTPException, status
from app.models.request import SolicitudRequest
from app.models.response import SolicitudResponse
from app.core.orchestrator import Orchestrator

logger = logging.getLogger(__name__)
router = APIRouter()

# Una sola instancia del orchestrator por proceso.
# Todos sus componentes internos son stateless, asi que no hay problema de concurrencia.
orchestrator = Orchestrator()


@router.post(
    "/solicitud",
    response_model=SolicitudResponse,
    status_code=status.HTTP_200_OK,
    summary="Procesar una solicitud entrante",
    description="Recibe una solicitud en texto libre, la analiza y retorna la clasificacion, prioridad y siguiente paso.",
)
def procesar_solicitud(request: SolicitudRequest):
    try:
        return orchestrator.procesar(request)

    except ValueError as e:
        # Errores de negocio: empresa no registrada, respuesta invalida del LLM, etc.
        logger.warning(f"Error de validacion procesando solicitud: {e}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e),
        )

    except Exception as e:
        # Cualquier error no anticipado se loguea con detalle para poder investigarlo
        logger.exception(f"Error inesperado procesando solicitud_id={request.solicitud_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error interno procesando la solicitud. Revise los logs del servicio.",
        )


@router.get(
    "/health",
    summary="Health check",
    description="Verifica que el servicio esta en linea.",
)
def health_check():
    return {"status": "ok"}


@router.get(
    "/companies",
    summary="Listar empresas registradas",
    description="Retorna la lista de empresas que tienen configuracion activa en el sistema.",
)
def listar_empresas():
    from app.registry.company_registry import registry
    return {"companies": registry.list_companies()}
