from pydantic import BaseModel
from typing import Optional


# Este modelo no es parte del contrato publico de la API.
# Es la estructura interna que el orchestrator va enriqueciendo
# a medida que cada componente del pipeline hace su trabajo.
# Separarlo del request y response evita que la logica interna
# quede acoplada al contrato externo.

class PipelineContext(BaseModel):
    compania: str
    solicitud_id: str
    solicitud_descripcion: str

    # Se puebla en el paso de analisis del LLM
    solicitud_tipo: Optional[str] = None
    solicitud_prioridad: Optional[str] = None
    solicitud_nombre_cliente: Optional[str] = None
    solicitud_tipo_id_cliente: Optional[str] = None
    solicitud_numero_id_cliente: Optional[str] = None
    justificacion: Optional[str] = None
    info_suficiente: Optional[bool] = None

    # Se puebla en el paso de routing y creacion de caso externo
    proximo_paso: Optional[str] = None
    solicitud_id_plataforma_externa: Optional[str] = None
