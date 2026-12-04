"""Configuración de pruebas: base SQLite temporal, datos sembrados y cliente HTTP."""
import os
import tempfile

# Debe fijarse ANTES de importar la app (config lee el entorno al importarse).
_DB_PATH = os.path.join(tempfile.gettempdir(), "concilia_test.db")
if os.path.exists(_DB_PATH):
    os.remove(_DB_PATH)
os.environ["DATABASE_URL"] = f"sqlite+pysqlite:///{_DB_PATH}"

import pytest
from fastapi.testclient import TestClient

from app.core.database import Base, SessionLocal, engine
from app.main import app
from app.seed import seed_si_vacio


@pytest.fixture(scope="session", autouse=True)
def preparar_bd():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_si_vacio(db)
    finally:
        db.close()
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client():
    return TestClient(app)


def token(client: TestClient, email: str, password: str) -> str:
    resp = client.post("/api/auth/login", data={"username": email, "password": password})
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


@pytest.fixture()
def auth_contador(client):
    return {"Authorization": f"Bearer {token(client, 'contador@concilia.test', 'contador123')}"}


@pytest.fixture()
def auth_residente(client):
    return {"Authorization": f"Bearer {token(client, 'residente@concilia.test', 'residente123')}"}
