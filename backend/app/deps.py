"""Dependencias compartidas: usuario autenticado y control de acceso por rol (RNF-001)."""
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models
from app.core.database import get_db
from app.core.security import decode_access_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login")

_CREDS_ERR = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="No autorizado",
    headers={"WWW-Authenticate": "Bearer"},
)


def usuario_actual(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
) -> models.Usuario:
    payload = decode_access_token(token)
    if not payload or "sub" not in payload:
        raise _CREDS_ERR
    user = db.scalar(select(models.Usuario).where(models.Usuario.email == payload["sub"]))
    if not user or not user.activo:
        raise _CREDS_ERR
    return user


def requiere_roles(*roles: str):
    """El servidor valida el permiso; no basta con ocultar botones en el frontend."""
    def verificar(user: models.Usuario = Depends(usuario_actual)) -> models.Usuario:
        if user.rol not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tienes permiso para acceder a esta sección.",
            )
        return user
    return verificar
