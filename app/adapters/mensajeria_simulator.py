import uuid
import logging
from app.adapters.base import ExternalPlatformAdapter

logger = logging.getLogger(__name__)


class MensajeriaSimulatorAdapter(ExternalPlatformAdapter):
    """
    Adaptador para la plataforma interna de MENSAJERIA DEL VALLE.

    Esta empresa usa un sistema propio con un formato de ID diferente
    al del simulador generico. Es un ejemplo de por que el patron de
    adaptadores es util: el orchestrator no necesita saber que cada
    empresa tiene su propio formato, solo llama a crear_caso().

    En produccion, aqui iria la llamada real al API de su plataforma,
    con autenticacion y manejo de errores especifico para ese sistema.
    """

    def crear_caso(self, solicitud_id: str, compania: str, descripcion: str, tipo: str, prioridad: str, justificacion: str) -> str:
        # Formato de ID propio de Mensajeria del Valle: MDV-XXXXXXXXXX
        caso_id = f"MDV-{uuid.uuid4().hex[:10].upper()}"
        logger.info(
            f"[MensajeriaDelValle] Caso creado | "
            f"solicitud_id={solicitud_id} | tipo={tipo} | prioridad={prioridad} | caso_id_externo={caso_id}"
        )
        return caso_id
