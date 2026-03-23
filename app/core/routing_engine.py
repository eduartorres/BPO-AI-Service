import logging
from app.registry.company_registry import CompanyConfig
from app.models.response import ProximoPaso

logger = logging.getLogger(__name__)


class RoutingEngine:
    """
    Determina el siguiente paso de una solicitud basandose en las
    delegaciones contratadas con la empresa.

    Esta logica es completamente determinista y no depende del LLM.
    Si el tipo de solicitud no aparece en ninguna delegacion, se escala
    a gestion externa como medida conservadora.
    """

    def determinar(self, tipo_solicitud: str, config: CompanyConfig) -> ProximoPaso:

        if tipo_solicitud in config.delegaciones_gestion_externa:
            logger.info(f"Tipo '{tipo_solicitud}' requiere gestion externa segun contrato con {config.nombre}")
            return ProximoPaso.GESTION_EXTERNA

        if tipo_solicitud in config.delegaciones_respuesta_directa:
            logger.info(f"Tipo '{tipo_solicitud}' puede resolverse con respuesta directa del BPO")
            return ProximoPaso.RESPUESTA_DIRECTA

        # Si el tipo no esta en ninguna lista de delegaciones es un caso no contemplado
        # en el contrato. Lo mas seguro es escalarlo externamente y que la empresa decida.
        logger.warning(
            f"Tipo '{tipo_solicitud}' no tiene delegacion definida para {config.nombre}. "
            f"Escalando a gestion externa por precaucion."
        )
        return ProximoPaso.GESTION_EXTERNA
