import yaml
from pathlib import Path
from typing import Optional
from dataclasses import dataclass, field


CONFIG_PATH = Path(__file__).resolve().parents[2] / "config" / "companies.yaml"


@dataclass
class ServicioExternoPrioridad:
    url: str
    campos: list[str]


@dataclass
class CompanyConfig:
    nombre: str
    categorias: list[str]
    reglas_prioridad: Optional[dict[str, str]]
    delegaciones_gestion_externa: list[str]
    delegaciones_respuesta_directa: list[str]
    plataforma_externa: str
    servicio_externo_prioridad: Optional[ServicioExternoPrioridad]


class CompanyRegistry:
    """
    Carga la configuracion de empresas desde el YAML y la expone
    con una interfaz simple. Todo lo que varia por empresa pasa por aqui.

    Si en el futuro la config migra a base de datos o a un servicio externo,
    solo cambia esta clase, nada mas del pipeline.
    """

    def __init__(self):
        self._companies: dict[str, CompanyConfig] = {}
        self._load()

    def _load(self):
        if not CONFIG_PATH.exists():
            raise FileNotFoundError(f"No se encontro el archivo de configuracion: {CONFIG_PATH}")

        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            raw = yaml.safe_load(f)

        for nombre, datos in raw.items():
            servicio_externo = None
            if datos.get("servicio_externo_prioridad"):
                sp = datos["servicio_externo_prioridad"]
                servicio_externo = ServicioExternoPrioridad(
                    url=sp["url"],
                    campos=sp["campos"]
                )

            self._companies[nombre.upper()] = CompanyConfig(
                nombre=nombre,
                categorias=datos.get("categorias", []),
                reglas_prioridad=datos.get("reglas_prioridad"),
                delegaciones_gestion_externa=datos.get("delegaciones", {}).get("gestion_externa", []),
                delegaciones_respuesta_directa=datos.get("delegaciones", {}).get("respuesta_directa", []),
                plataforma_externa=datos.get("plataforma_externa", "default_simulator"),
                servicio_externo_prioridad=servicio_externo
            )

    def get(self, compania: str) -> CompanyConfig:
        """
        Retorna la config de la empresa. Lanza excepcion si no esta registrada.
        Falla rapido para que el orchestrator pueda retornar un error claro al cliente.
        """
        key = compania.strip().upper()
        if key not in self._companies:
            raise ValueError(f"Empresa no registrada en el sistema: '{compania}'")
        return self._companies[key]

    def exists(self, compania: str) -> bool:
        return compania.strip().upper() in self._companies

    def list_companies(self) -> list[str]:
        return list(self._companies.keys())


# Instancia global. La config se carga una sola vez al arrancar el servicio.
# Si se necesita recargar en caliente en el futuro, se agrega un metodo reload() aqui.
registry = CompanyRegistry()
