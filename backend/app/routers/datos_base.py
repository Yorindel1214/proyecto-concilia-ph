"""Datos base de la copropiedad: unidades, inmobiliarias y proveedores (RF-005, RF-006)."""
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.core.database import get_db
from app.deps import requiere_roles

router = APIRouter(prefix="/api/datos-base", tags=["datos-base"])

# El residente no accede a los datos base (RN-012).
_roles = requiere_roles("admin", "contador", "revisor")


@router.get("/unidades", response_model=list[schemas.UnidadOut])
def unidades(user: models.Usuario = Depends(_roles), db: Session = Depends(get_db)):
    return db.scalars(
        select(models.Unidad)
        .where(models.Unidad.copropiedad_id == user.copropiedad_id)
        .order_by(models.Unidad.numero)
    ).all()


@router.get("/inmobiliarias", response_model=list[schemas.InmobiliariaOut])
def inmobiliarias(user: models.Usuario = Depends(_roles), db: Session = Depends(get_db)):
    return db.scalars(
        select(models.Inmobiliaria).where(
            models.Inmobiliaria.copropiedad_id == user.copropiedad_id
        )
    ).all()


@router.get("/proveedores", response_model=list[schemas.ProveedorOut])
def proveedores(user: models.Usuario = Depends(_roles), db: Session = Depends(get_db)):
    return db.scalars(
        select(models.Proveedor).where(models.Proveedor.copropiedad_id == user.copropiedad_id)
    ).all()
