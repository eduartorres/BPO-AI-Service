from pydantic import BaseModel, field_validator
from typing import Optional


class SolicitudRequest(BaseModel):
    compania: str
    solicitud_id: str
    solicitud_descripcion: str

    # Normalizamos la compania a mayusculas para evitar problemas de matching
    # con la config (el analista puede escribir "gases del orinoco" o "GASES DEL ORINOCO")
    @field_validator("compania")
    @classmethod
    def normalizar_compania(cls, v: str) -> str:
        return v.strip().upper()

    @field_validator("solicitud_id", "solicitud_descripcion")
    @classmethod
    def no_vacio(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("El campo no puede estar vacio")
        return v.strip()
