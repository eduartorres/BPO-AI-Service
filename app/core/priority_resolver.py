import logging
import httpx
from typing import Optional
from app.registry.company_registry import CompanyConfig

logger = logging.getLogger(__name__)

PRIORIDADES_VALIDAS = {"Alta", "Media", "Baja"}

# Prioridad por defecto si ningun mecanismo logra determinarla.
# Es preferible asignar Alta por defecto que dejar un caso sin atencion.
PRIORIDAD_FALLBACK = "Alta"


class PriorityResolver:
    """
    Determina la prioridad de una solicitud segun la estrategia configurada
    para la empresa. El orden de precedencia es:

    1. Servicio externo del cliente (si esta configurado)
    2. Reglas locales en el YAML (si estan definidas)
    3. Fallback a Alta (caso defensivo)

    Esta clase no sabe nada del LLM ni del texto original,
    solo trabaja con el tipo de solicitud ya clasificado.
    """

    def resolver(
        self,
        tipo_solicitud: str,
        config: CompanyConfig,
        tipo_documento: Optional[str] = None,
        numero_documento: Optional[str] = None,
    ) -> str:

        # Estrategia 1: servicio externo del cliente
        if config.servicio_externo_prioridad:
            prioridad = self._llamar_servicio_externo(
                config=config,
                tipo_solicitud=tipo_solicitud,
                tipo_documento=tipo_documento,
                numero_documento=numero_documento,
            )
            if prioridad:
                logger.info(f"Prioridad obtenida de servicio externo: {prioridad}")
                return prioridad
            # Si el servicio falla, caemos a la siguiente estrategia en lugar de romper el flujo
            logger.warning("Servicio externo de prioridad no disponible, usando reglas locales como fallback")

        # Estrategia 2: reglas locales en config
        if config.reglas_prioridad:
            prioridad = config.reglas_prioridad.get(tipo_solicitud)
            if prioridad and prioridad in PRIORIDADES_VALIDAS:
                logger.info(f"Prioridad obtenida de reglas locales: {prioridad}")
                return prioridad
            logger.warning(f"Tipo '{tipo_solicitud}' no tiene regla local de prioridad para {config.nombre}")

        # Estrategia 3: fallback defensivo
        logger.warning(f"No se pudo determinar prioridad para '{tipo_solicitud}' en {config.nombre}. Asignando {PRIORIDAD_FALLBACK}")
        return PRIORIDAD_FALLBACK

    def _llamar_servicio_externo(
        self,
        config: CompanyConfig,
        tipo_solicitud: str,
        tipo_documento: Optional[str],
        numero_documento: Optional[str],
    ) -> Optional[str]:
        """
        Llama al endpoint externo del cliente para obtener la prioridad.
        Si falla por cualquier razon (timeout, error HTTP, respuesta inesperada),
        retorna None para que el resolver use el fallback.
        """
        sp = config.servicio_externo_prioridad
        payload = {
            "tipo_documento": tipo_documento,
            "numero_documento": numero_documento,
            "tipo_solicitud": tipo_solicitud,
        }

        try:
            response = httpx.post(sp.url, json=payload, timeout=5.0)
            response.raise_for_status()
            data = response.json()
            prioridad = data.get("prioridad")
            if prioridad not in PRIORIDADES_VALIDAS:
                logger.warning(f"Servicio externo retorno prioridad invalida: {prioridad}")
                return None
            return prioridad

        except httpx.TimeoutException:
            logger.error(f"Timeout al llamar servicio externo de prioridad: {sp.url}")
            return None
        except httpx.HTTPStatusError as e:
            logger.error(f"Error HTTP del servicio externo de prioridad: {e.response.status_code}")
            return None
        except Exception as e:
            logger.error(f"Error inesperado al llamar servicio externo de prioridad: {e}")
            return None
