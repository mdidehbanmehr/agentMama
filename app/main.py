import logging
from fastapi import FastAPI
from .controllers.products import router as products_router
from .controllers.health.router import router as health_router

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    app = FastAPI(title="Product Feed Enhancer", version="1.0.0")

    app.include_router(health_router)
    app.include_router(products_router)

    return app


app = create_app()
