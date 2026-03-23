import logging
from datetime import date

from app.models.request import SolicitudRequest
from app.models.response import SolicitudResponse, ProximoPaso, EstadoCaso
from app.models.pipeline_context import PipelineContext
from app.registry.company_registry import registry
from app.core.ai_processor import AIProcessor
from app.core.priority_resolver import PriorityResolver
from app.core.routing_engine import RoutingEngine
from app.adapters.adapter_factory import get_adapter

logger = logging.getLogger(__name__)


class Orchestrator:
    """
    Coordina el flujo completo de una solicitud de principio a fin.

    Cada componente tiene una responsabilidad clara y el orchestrator
    simplemente los llama en orden, pasando el contexto entre ellos.
    Si cualquier paso falla, la excepcion sube hasta la capa de API
    donde se maneja y se retorna un error apropiado al cliente.
    """

    def __init__(self):
        self.ai_processor = AIProcessor()
        self.priority_resolver = PriorityResolver()
        self.routing_engine = RoutingEngine()

    def procesar(self, request: SolicitudRequest) -> SolicitudResponse:
        logger.info(f"Iniciando procesamiento | solicitud_id={request.solicitud_id} | compania={request.compania}")

        # El contexto viaja entre pasos y se va enriqueciendo
        ctx = PipelineContext(
            compania=request.compania,
            solicitud_id=request.solicitud_id,
            solicitud_descripcion=request.solicitud_descripcion,
        )

        # Paso 1: verificar que la empresa existe en el sistema
        config = registry.get(request.compania)

        # Paso 2 y 3: el LLM lee el texto, verifica info minima, clasifica y extrae entidades
        analisis = self.ai_processor.analizar(
            descripcion=ctx.solicitud_descripcion,
            categorias=config.categorias,
        )

        ctx.info_suficiente = analisis.get("info_suficiente", False)
        ctx.solicitud_tipo = analisis.get("solicitud_tipo")
        ctx.justificacion = analisis.get("justificacion", "Informacion insuficiente para procesar la solicitud")
        ctx.solicitud_nombre_cliente = analisis.get("solicitud_nombre_cliente")
        ctx.solicitud_tipo_id_cliente = analisis.get("solicitud_tipo_id_cliente")
        ctx.solicitud_numero_id_cliente = analisis.get("solicitud_numero_id_cliente")

        # Si la info es insuficiente, cerramos aqui sin continuar
        if not ctx.info_suficiente:
            logger.info(f"Solicitud cerrada por informacion insuficiente | solicitud_id={ctx.solicitud_id}")
            return self._construir_response(ctx, ProximoPaso.CIERRE_POR_INFORMACION_INSUFICIENTE, EstadoCaso.CERRADO)

        # Paso 4: determinar prioridad segun la estrategia de la empresa
        ctx.solicitud_prioridad = self.priority_resolver.resolver(
            tipo_solicitud=ctx.solicitud_tipo,
            config=config,
            tipo_documento=ctx.solicitud_tipo_id_cliente,
            numero_documento=ctx.solicitud_numero_id_cliente,
        )

        # Paso 5: determinar siguiente paso segun delegaciones contratadas
        proximo_paso = self.routing_engine.determinar(
            tipo_solicitud=ctx.solicitud_tipo,
            config=config,
        )

        # Paso 6: si requiere gestion externa, crear el caso en la plataforma del cliente
        if proximo_paso == ProximoPaso.GESTION_EXTERNA:
            adapter = get_adapter(config.plataforma_externa)
            ctx.solicitud_id_plataforma_externa = adapter.crear_caso(
                solicitud_id=ctx.solicitud_id,
                compania=ctx.compania,
                descripcion=ctx.solicitud_descripcion,
                tipo=ctx.solicitud_tipo,
                prioridad=ctx.solicitud_prioridad,
                justificacion=ctx.justificacion,
            )
            estado = EstadoCaso.PENDIENTE
        else:
            estado = EstadoCaso.CERRADO

        logger.info(
            f"Procesamiento completado | solicitud_id={ctx.solicitud_id} | "
            f"tipo={ctx.solicitud_tipo} | prioridad={ctx.solicitud_prioridad} | "
            f"proximo_paso={proximo_paso}"
        )

        return self._construir_response(ctx, proximo_paso, estado)

    def _construir_response(self, ctx: PipelineContext, proximo_paso: ProximoPaso, estado: EstadoCaso) -> SolicitudResponse:
        return SolicitudResponse(
            compania=ctx.compania,
            solicitud_id=ctx.solicitud_id,
            solicitud_fecha=date.today(),
            solicitud_tipo=ctx.solicitud_tipo,
            solicitud_prioridad=ctx.solicitud_prioridad,
            solicitud_nombre_cliente=ctx.solicitud_nombre_cliente,
            solicitud_tipo_id_cliente=ctx.solicitud_tipo_id_cliente,
            solicitud_numero_id_cliente=ctx.solicitud_numero_id_cliente,
            solicitud_id_plataforma_externa=ctx.solicitud_id_plataforma_externa,
            proximo_paso=proximo_paso,
            justificacion=ctx.justificacion,
            estado=estado,
        )
