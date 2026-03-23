import os
import json
import logging
from groq import Groq
from typing import Optional

logger = logging.getLogger(__name__)


# El prompt del sistema define con precision el rol del modelo.
# No le pedimos que decida prioridad ni siguiente paso, eso lo hace
# la logica de negocio. Solo le pedimos que entienda el texto.
SYSTEM_PROMPT = """Eres un asistente especializado en analisis de solicitudes para un BPO.
Tu unica funcion es leer el texto libre de una solicitud y extraer informacion estructurada.

Debes retornar UNICAMENTE un objeto JSON valido, sin texto adicional, sin markdown, sin explicaciones.

El JSON debe tener exactamente estos campos:
{
  "info_suficiente": true o false,
  "solicitud_tipo": "categoria que mejor aplica segun la lista provista, o null si info insuficiente",
  "solicitud_nombre_cliente": "nombre del solicitante si aparece en el texto, o null",
  "solicitud_tipo_id_cliente": "tipo de documento (CC, NIT, CE, PA, etc) si aparece, o null",
  "solicitud_numero_id_cliente": "numero del documento si aparece, o null",
  "justificacion": "una oracion clara que explique el tipo asignado y por que, incorporando datos del texto"
}

Para determinar si la informacion es suficiente, verifica que el texto tenga al menos:
- Que describe el problema o lo que necesita
- Algun contexto de cuando o con que ocurrio

Si el texto es vago, sin contexto o incomprensible, info_suficiente debe ser false.
"""


class AIProcessor:
    """
    Encapsula toda la interaccion con el LLM.

    Recibe el texto de la solicitud y las categorias validas de la empresa,
    y retorna un diccionario con los campos extraidos. Si el LLM falla o
    retorna algo que no es JSON valido, lanza una excepcion para que el
    orchestrator la maneje.
    """

    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise EnvironmentError("La variable de entorno GROQ_API_KEY no esta configurada")
        self.client = Groq(api_key=api_key)
        self.model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

    def analizar(self, descripcion: str, categorias: list[str]) -> dict:
        """
        Llama al LLM con el texto de la solicitud y las categorias validas.
        Retorna el JSON parseado con los campos extraidos.
        """
        categorias_str = "\n".join(f"- {c}" for c in categorias)
        user_prompt = f"""Categorias validas para esta empresa:
{categorias_str}

Texto de la solicitud:
{descripcion}

Analiza el texto y retorna el JSON con los campos solicitados.
El campo solicitud_tipo debe ser exactamente uno de los valores de la lista de categorias validas."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0,  # queremos respuestas deterministas
                max_tokens=512,
            )

            raw = response.choices[0].message.content.strip()
            resultado = json.loads(raw)
            self._validar_estructura(resultado)
            return resultado

        except json.JSONDecodeError as e:
            logger.error(f"El LLM retorno un JSON invalido: {e}. Respuesta raw: {raw}")
            raise ValueError(f"Respuesta invalida del modelo de lenguaje: {e}")

        except Exception as e:
            logger.error(f"Error al llamar al LLM: {e}")
            raise

    def _validar_estructura(self, resultado: dict):
        campos_requeridos = ["info_suficiente", "solicitud_tipo", "justificacion"]
        for campo in campos_requeridos:
            if campo not in resultado:
                raise ValueError(f"El LLM no retorno el campo requerido: '{campo}'")
