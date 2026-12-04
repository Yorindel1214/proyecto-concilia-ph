"""Utilidades compartidas por los routers."""
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models


def obtener_extracto(db: Session, copropiedad_id: int, periodo: str | None) -> models.Extracto:
    q = select(models.Extracto).where(models.Extracto.copropiedad_id == copropiedad_id)
    if periodo:
        q = q.where(models.Extracto.periodo == periodo)
    else:
        q = q.order_by(models.Extracto.periodo.desc())
    extracto = db.scalars(q).first()
    if not extracto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No hay extracto para el periodo solicitado.",
        )
    return extracto


def movimiento_to_dict(mov: models.Movimiento) -> dict:
    r = mov.resultado
    resultado = None
    if r:
        resultado = {
            "estado": r.estado,
            "numero": r.unidad.numero if r.unidad else None,
            "destino": r.destino,
            "concepto": r.concepto,
            "motivo": r.motivo,
            "metodo": r.metodo,
        }
    return {
        "id": mov.id, "orden": mov.orden, "fecha": mov.fecha,
        "descripcion": mov.descripcion, "referencia": mov.referencia,
        "valor": mov.valor, "resultado": resultado,
    }
