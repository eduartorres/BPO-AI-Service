import logging
import os
from dotenv import load_dotenv
from fastapi import FastAPI
from app.api.routes import router

load_dotenv()

# Configuracion basica de logging. En produccion esto se reemplaza
# por un handler estructurado (JSON) para integrarse con el stack de observabilidad.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

app = FastAPI(
    title="BPO AI Service",
    description="Microservicio de inteligencia artificial para automatizar la gestion de solicitudes del BPO.",
    version="1.0.0",
)

app.include_router(router, prefix="/api/v1")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
