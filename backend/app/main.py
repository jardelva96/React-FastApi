# ============================================================
# APP ENTRYPOINT
# ============================================================

import logging
import time

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.config import settings
from app.database import Base, engine
from app.routers import auth_router, categoria_router, dashboard_router, produto_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.app_name,
    description="API REST para gestao de produtos, categorias e autenticacao.",
    version=settings.app_version,
    docs_url="/docs" if settings.environment != "production" else None,
    redoc_url="/redoc" if settings.environment != "production" else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start
    logger.info(
        "%s %s status=%s duration=%.3fs",
        request.method,
        request.url.path,
        response.status_code,
        duration,
    )
    return response


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    logger.error("Unhandled error: %s", exc, exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Erro interno do servidor"},
    )


app.include_router(auth_router, prefix="/api/v1/auth", tags=["Autenticacao"])
app.include_router(produto_router, prefix="/api/v1/produtos", tags=["Produtos"])
app.include_router(categoria_router, prefix="/api/v1/categorias", tags=["Categorias"])
app.include_router(dashboard_router, prefix="/api/v1/stats", tags=["Dashboard"])


@app.get("/health", tags=["Sistema"])
def health_check():
    db_status = "ok"
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception:
        db_status = "error"

    status_value = "ok" if db_status == "ok" else "degraded"
    return {
        "status": status_value,
        "database": db_status,
        "ambiente": settings.environment,
        "versao": settings.app_version,
    }


@app.on_event("startup")
async def startup():
    if settings.environment == "development" and settings.auto_create_tables:
        try:
            Base.metadata.create_all(bind=engine)
            logger.info("Database tables checked/created")
        except Exception as exc:
            logger.warning("Database auto-create skipped: %s", exc)

    logger.info("API iniciada em modo %s", settings.environment)
    if settings.environment != "production":
        logger.info("Documentacao disponivel em: http://localhost:%s/docs", settings.port)
