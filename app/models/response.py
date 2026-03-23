from pydantic import BaseModel
from typing import Optional
from enum import Enum
from datetime import date


class ProximoPaso(str, Enum):
    GESTION_EXTERNA = "GESTION_EXTERNA"
    RESPUESTA_DIRECTA = "RESPUESTA_DIRECTA"
    CIERRE_POR_INFORMACION_INSUFICIENTE = "CIERRE_POR_INFORMACION_INSUFICIENTE"


class EstadoCaso(str, Enum):
    PENDIENTE = "pendiente"
    CERRADO = "cerrado"


class SolicitudResponse(BaseModel):
    compania: str
    solicitud_id: str
    solicitud_fecha: date

    # Resultado del analisis del LLM
    solicitud_tipo: Optional[str] = None
    solicitud_prioridad: Optional[str] = None

    # Entidades extraidas del texto libre
    solicitud_nombre_cliente: Optional[str] = None
    solicitud_tipo_id_cliente: Optional[str] = None
    solicitud_numero_id_cliente: Optional[str] = None

    # Resultado de la gestion
    solicitud_id_plataforma_externa: Optional[str] = None
    proximo_paso: ProximoPaso
    justificacion: str
    estado: EstadoCaso
