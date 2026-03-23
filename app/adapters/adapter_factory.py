from app.adapters.base import ExternalPlatformAdapter
from app.adapters.default_simulator import DefaultSimulatorAdapter
from app.adapters.mensajeria_simulator import MensajeriaSimulatorAdapter


# Registro de adaptadores disponibles.
# La clave debe coincidir con el valor de 'plataforma_externa' en companies.yaml.
# Agregar una nueva plataforma es agregar una entrada aqui y crear la clase correspondiente.
ADAPTER_REGISTRY: dict[str, ExternalPlatformAdapter] = {
    "default_simulator": DefaultSimulatorAdapter(),
    "mensajeria_simulator": MensajeriaSimulatorAdapter(),
}


def get_adapter(plataforma_externa: str) -> ExternalPlatformAdapter:
    """
    Retorna el adaptador correspondiente a la plataforma configurada para la empresa.
    Si la clave no existe en el registro, usa el simulador por defecto y lo advierte en el log.
    """
    adapter = ADAPTER_REGISTRY.get(plataforma_externa)
    if adapter is None:
        import logging
        logging.getLogger(__name__).warning(
            f"Adaptador '{plataforma_externa}' no encontrado. Usando default_simulator."
        )
        return ADAPTER_REGISTRY["default_simulator"]
    return adapter
