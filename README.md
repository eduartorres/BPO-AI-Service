# BPO AI Service

Microservicio de inteligencia artificial que automatiza los pasos 1 al 6 del proceso de gestion de solicitudes de un BPO. Recibe solicitudes en texto libre via API REST, las analiza con un LLM, aplica las reglas de negocio de cada empresa cliente y determina el siguiente paso operativo.

---

## Requisitos

- Python 3.11 o superior
- Una API key de Groq (gratuita en https://console.groq.com/keys)

---

## Configuracion local

1. Clonar el repositorio:

```bash
git clone <url-del-repositorio>
cd bpo-ai-service
```

2. Crear el entorno virtual e instalar dependencias:

```bash
python -m venv venv
source venv/bin/activate       # en Windows: venv\Scripts\activate
pip install -r requirements.txt
```

3. Configurar las variables de entorno:

```bash
cp .env.example .env
# Editar .env y colocar la GROQ_API_KEY
```

4. Levantar el servicio:

```bash
uvicorn app.main:app --reload
```

El servicio queda disponible en `http://localhost:8000`. La documentacion interactiva de la API esta en `http://localhost:8000/docs`.

---

## Ejecucion de tests

```bash
pytest tests/ -v
```

Los tests no requieren API key porque mockean el LLM. Cubren los casos principales: solicitud completa con gestion externa, informacion insuficiente, empresa no registrada y respuesta directa.

---

## Uso de la API

### Procesar una solicitud

```
POST /api/v1/solicitud
```

```json
{
  "compania": "GASES DEL ORINOCO",
  "solicitud_id": "REQ-001",
  "solicitud_descripcion": "Mi nombre es Juana y mi numero de cedula es 102045678. Solicito una revision urgente porque la estufa que compre hace 2 semanas presenta fallas, no esta haciendo contacto con la llave del gas."
}
```

Respuesta esperada:

```json
{
  "compania": "GASES DEL ORINOCO",
  "solicitud_id": "REQ-001",
  "solicitud_fecha": "2026-02-06",
  "solicitud_tipo": "Incidente tecnico",
  "solicitud_prioridad": "Alta",
  "solicitud_nombre_cliente": "Juana",
  "solicitud_tipo_id_cliente": "CC",
  "solicitud_numero_id_cliente": "102045678",
  "solicitud_id_plataforma_externa": "EXT-A3F9C12B4D",
  "proximo_paso": "GESTION_EXTERNA",
  "justificacion": "La usuaria Juana reporta falla tecnica en estufa adquirida recientemente. El caso requiere intervencion presencial segun las delegaciones contratadas con la empresa.",
  "estado": "pendiente"
}
```

### Otros endpoints

```
GET /api/v1/health        # verifica que el servicio esta en linea
GET /api/v1/companies     # lista las empresas registradas en el sistema
```

---

## Estructura del proyecto

```
bpo-ai-service/
├── app/
│   ├── main.py                      # entry point FastAPI
│   ├── api/
│   │   └── routes.py                # endpoints REST
│   ├── core/
│   │   ├── orchestrator.py          # coordina el pipeline completo
│   │   ├── ai_processor.py          # integracion con el LLM (Groq)
│   │   ├── priority_resolver.py     # resolucion de prioridad por empresa
│   │   └── routing_engine.py        # determina el siguiente paso operativo
│   ├── adapters/
│   │   ├── base.py                  # interfaz comun para plataformas externas
│   │   ├── default_simulator.py     # simulador generico
│   │   ├── mensajeria_simulator.py  # adaptador especifico MENSAJERIA DEL VALLE
│   │   └── adapter_factory.py       # resuelve el adaptador correcto por empresa
│   ├── registry/
│   │   └── company_registry.py      # carga y expone la config de empresas
│   └── models/
│       ├── request.py               # esquema del input
│       ├── response.py              # esquema del output
│       └── pipeline_context.py      # modelo interno del pipeline
├── config/
│   └── companies.yaml               # configuracion de todas las empresas
├── tests/
│   └── test_pipeline.py
├── .env.example
├── requirements.txt
└── README.md
```

---

## Agregar una nueva empresa

Solo requiere agregar un bloque en `config/companies.yaml`. No hay que tocar ninguna linea de codigo:

```yaml
NUEVA EMPRESA:
  categorias:
    - Tipo A
    - Tipo B
  reglas_prioridad:
    Tipo A: Alta
    Tipo B: Baja
  delegaciones:
    gestion_externa:
      - Tipo A
    respuesta_directa:
      - Tipo B
  plataforma_externa: default_simulator
  servicio_externo_prioridad: null
```

## Agregar una nueva plataforma externa

1. Crear una clase en `app/adapters/` que herede de `ExternalPlatformAdapter` e implemente `crear_caso()`.
2. Registrarla en `app/adapters/adapter_factory.py` con una clave.
3. Usar esa clave en el campo `plataforma_externa` de la empresa en `companies.yaml`.

---

## Variables de entorno

| Variable     | Requerida | Descripcion                                      | Valor por defecto          |
|--------------|-----------|--------------------------------------------------|----------------------------|
| GROQ_API_KEY | Si        | API key de Groq para el modelo de lenguaje       | -                          |
| GROQ_MODEL   | No        | Modelo de Groq a usar                            | llama-3.3-70b-versatile    |
