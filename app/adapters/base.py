from abc import ABC, abstractmethod


class ExternalPlatformAdapter(ABC):
    """
    Contrato que debe cumplir cualquier adaptador de plataforma externa.

    Cada empresa puede tener su propia plataforma de gestion de casos
    (Salesforce, ServiceNow, sistema propio, etc). Esta interfaz asegura
    que el orchestrator siempre interactue de la misma manera, sin importar
    cual sea la plataforma detras.

    Para agregar una nueva plataforma: crear una clase que herede de esta
    e implementar el metodo crear_caso. Luego registrarla en adapter_factory.py.
    """

    @abstractmethod
    def crear_caso(self, solicitud_id: str, compania: str, descripcion: str, tipo: str, prioridad: str, justificacion: str) -> str:
        """
        Crea el caso en la plataforma externa y retorna el ID asignado por esa plataforma.
        Lanza una excepcion si la creacion falla.
        """
        pass
