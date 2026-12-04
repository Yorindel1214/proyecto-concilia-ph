"""Estado de cuenta por unidad (RF-017). El residente solo consulta la suya (RN-012)."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import models, schemas
from app.core.database import get_db
from app.deps import requiere_roles, usuario_actual
from app.routers.common import obtener_extracto
from app.services import cartera as svc

router = APIRouter(prefix="/api/cartera", tags=["cartera"])


@router.get("", response_model=list[schemas.CarteraFilaOut])
def cartera_general(
    periodo: str | None = None,
    user: models.Usuario = Depends(requiere_roles("admin", "contador", "revisor")),
    db: Session = Depends(get_db),
):
    extracto = obtener_extracto(db, user.copropiedad_id, periodo)
    return svc.cartera(db, extracto)


@router.get("/mi-cuenta", response_model=schemas.EstadoCuentaOut)
def mi_cuenta(
    periodo: str | None = None,
    user: models.Usuario = Depends(usuario_actual),
    db: Session = Depends(get_db),
):
    """Estado de cuenta del apartamento asociado al usuario (pensado para el residente)."""
    unidad = db.get(models.Unidad, user.unidad_id) if user.unidad_id else None
    if not unidad:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "Tu usuario no tiene un apartamento asociado.",
        )
    extracto = obtener_extracto(db, user.copropiedad_id, periodo)
    return svc.estado_cuenta(db, extracto, unidad.numero)


@router.get("/{numero}", response_model=schemas.EstadoCuentaOut)
def estado_cuenta(
    numero: str,
    periodo: str | None = None,
    user: models.Usuario = Depends(usuario_actual),
    db: Session = Depends(get_db),
):
    # El residente solo puede ver el apartamento asociado a su usuario.
    if user.rol == "residente":
        propia = db.get(models.Unidad, user.unidad_id) if user.unidad_id else None
        if not propia or propia.numero != numero:
            raise HTTPException(
                status.HTTP_403_FORBIDDEN,
                "Solo puedes consultar el estado de cuenta de tu apartamento.",
            )
    extracto = obtener_extracto(db, user.copropiedad_id, periodo)
    data = svc.estado_cuenta(db, extracto, numero)
    if not data:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Apartamento no encontrado.")
    return data
