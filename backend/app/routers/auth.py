"""Autenticación: ingreso por correo y token JWT (RF-001, RNF-003)."""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.core.database import get_db
from app.core.security import create_access_token, verify_password
from app.deps import usuario_actual

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=schemas.TokenOut)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # El campo 'username' del formulario OAuth2 transporta el correo.
    user = db.scalar(select(models.Usuario).where(models.Usuario.email == form.username))
    # Mensaje genérico: no se revela cuál dato falló (RF-001).
    if not user or not user.activo or not verify_password(form.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo, contraseña o código incorrectos. Verifica e inténtalo de nuevo.",
        )
    token = create_access_token(subject=user.email, rol=user.rol)
    return schemas.TokenOut(access_token=token)


@router.get("/me", response_model=schemas.UsuarioOut)
def me(user: models.Usuario = Depends(usuario_actual)):
    return user
