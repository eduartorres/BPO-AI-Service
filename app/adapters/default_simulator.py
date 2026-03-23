import uuid
import logging
from app.adapters.base import ExternalPlatformAdapter

logger = logging.getLogger(__name__)


class DefaultSimulatorAdapter(ExternalPlatformAdapter):
    """
    Simulador generico que representa una plataforma externa de gestion de casos.
    Genera un ID unico y registra la operacion en el log.

    En produccion, esta clase seria reemplazada por un adaptador real que
    llama al API de la plataforma del cliente (Salesforce, ServiceNow, etc).
    La interfaz para el orchestrator permanece identica.
    """

    def crear_caso(self, solicitud_id: str, compania: str, descripcion: str, tipo: str, prioridad: str, justificacion: str) -> str:
        caso_id = f"EXT-{uuid.uuid4().hex[:10].upper()}"
        logger.info(
            f"[Simulador] Caso creado en plataforma externa | "
            f"solicitud_id={solicitud_id} | compania={compania} | "
            f"tipo={tipo} | prioridad={prioridad} | caso_id_externo={caso_id}"
        )
        return caso_id
