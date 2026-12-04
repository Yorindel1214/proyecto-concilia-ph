"""Punto de entrada de la API CONCILIA PH (monolito modular, DEC-01)."""
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import OperationalError

from app.core.config import settings
from app.core.database import Base, SessionLocal, engine
from app.routers import auth, cartera, conciliacion, datos_base


def _esperar_db(intentos: int = 10, espera: float = 2.0):
    """La base PostgreSQL puede tardar en aceptar conexiones al levantar con Docker."""
    for i in range(intentos):
        try:
            with engine.connect():
                return
        except OperationalError:
            if i == intentos - 1:
                raise
            time.sleep(espera)


@asynccontextmanager
async def lifespan(app: FastAPI):
    _esperar_db()
    Base.metadata.create_all(bind=engine)
    from app.seed import seed_si_vacio
    db = SessionLocal()
    try:
        seed_si_vacio(db)
    finally:
        db.close()
    yield


app = FastAPI(title=settings.app_name, version=settings.api_version, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(datos_base.router)
app.include_router(conciliacion.router)
app.include_router(cartera.router)


@app.get("/api/health", tags=["salud"])
def health():
    return {"status": "ok", "app": settings.app_name, "version": settings.api_version}
