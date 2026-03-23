import pytest
from unittest.mock import patch, MagicMock
from app.models.request import SolicitudRequest
from app.models.response import ProximoPaso, EstadoCaso
from app.core.orchestrator import Orchestrator


# Respuesta simulada del LLM para no hacer llamadas reales en los tests
MOCK_ANALISIS_COMPLETO = {
    "info_suficiente": True,
    "solicitud_tipo": "Incidente tecnico",
    "solicitud_nombre_cliente": "Juana",
    "solicitud_tipo_id_cliente": "CC",
    "solicitud_numero_id_cliente": "102045678",
    "justificacion": "La usuaria reporta falla tecnica en estufa adquirida recientemente.",
}

MOCK_ANALISIS_INCOMPLETO = {
    "info_suficiente": False,
    "solicitud_tipo": None,
    "solicitud_nombre_cliente": None,
    "solicitud_tipo_id_cliente": None,
    "solicitud_numero_id_cliente": None,
    "justificacion": "El texto no describe el problema ni provee contexto suficiente.",
}


@pytest.fixture
def orchestrator():
    # Evitamos que el constructor del AIProcessor falle si no hay API key en el entorno de tests
    with patch("app.core.ai_processor.Groq"):
        return Orchestrator()


def test_solicitud_completa_gestion_externa(orchestrator):
    """
    Caso feliz: solicitud con info suficiente que debe escalar a gestion externa.
    """
    request = SolicitudRequest(
        compania="GASES DEL ORINOCO",
        solicitud_id="REQ-001",
        solicitud_descripcion="Mi nombre es Juana, CC 102045678. La estufa que compre hace 2 semanas falla.",
    )

    with patch.object(orchestrator.ai_processor, "analizar", return_value=MOCK_ANALISIS_COMPLETO):
        response = orchestrator.procesar(request)

    assert response.proximo_paso == ProximoPaso.GESTION_EXTERNA
    assert response.solicitud_prioridad == "Alta"
    assert response.estado == EstadoCaso.PENDIENTE
    assert response.solicitud_id_plataforma_externa is not None


def test_solicitud_informacion_insuficiente(orchestrator):
    """
    El LLM determina que no hay informacion suficiente: debe cerrar inmediatamente.
    """
    request = SolicitudRequest(
        compania="GASES DEL ORINOCO",
        solicitud_id="REQ-002",
        solicitud_descripcion="Hola",
    )

    with patch.object(orchestrator.ai_processor, "analizar", return_value=MOCK_ANALISIS_INCOMPLETO):
        response = orchestrator.procesar(request)

    assert response.proximo_paso == ProximoPaso.CIERRE_POR_INFORMACION_INSUFICIENTE
    assert response.estado == EstadoCaso.CERRADO
    assert response.solicitud_id_plataforma_externa is None


def test_empresa_no_registrada(orchestrator):
    """
    Si llega una solicitud de una empresa que no esta en el YAML, debe fallar con ValueError.
    """
    request = SolicitudRequest(
        compania="EMPRESA FANTASMA",
        solicitud_id="REQ-003",
        solicitud_descripcion="Solicitud de prueba.",
    )

    with pytest.raises(ValueError, match="Empresa no registrada"):
        orchestrator.procesar(request)


def test_solicitud_respuesta_directa(orchestrator):
    """
    Solicitud de tipo 'Consulta de servicio' debe quedar como respuesta directa del BPO.
    """
    mock_analisis = {**MOCK_ANALISIS_COMPLETO, "solicitud_tipo": "Consulta de servicio"}

    request = SolicitudRequest(
        compania="GASES DEL ORINOCO",
        solicitud_id="REQ-004",
        solicitud_descripcion="Quiero saber el horario de atencion al cliente.",
    )

    with patch.object(orchestrator.ai_processor, "analizar", return_value=mock_analisis):
        response = orchestrator.procesar(request)

    assert response.proximo_paso == ProximoPaso.RESPUESTA_DIRECTA
    assert response.estado == EstadoCaso.CERRADO
    assert response.solicitud_id_plataforma_externa is None
