"""Conciliación del extracto y bandeja de pendientes (RF-007 a RF-013, CU-001, CU-003)."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.core.database import get_db
from app.deps import requiere_roles, usuario_actual
from app.routers.common import movimiento_to_dict, obtener_extracto
from app.services import conciliacion as svc
from app.services.conciliacion import solo_digitos

router = APIRouter(prefix="/api", tags=["conciliacion"])

_consulta = requiere_roles("admin", "contador", "revisor")
_contador = requiere_roles("contador")


def _payload(db: Session, extracto: models.Extracto) -> dict:
    return {
        "resumen": svc.resumen(db, extracto),
        "movimientos": [movimiento_to_dict(m) for m in extracto.movimientos],
    }


@router.post("/conciliacion/ejecutar", response_model=schemas.ConciliacionOut)
def ejecutar(
    periodo: str | None = None,
    user: models.Usuario = Depends(_contador),
    db: Session = Depends(get_db),
):
    extracto = obtener_extracto(db, user.copropiedad_id, periodo)
    svc.conciliar_extracto(db, extracto)
    db.add(models.Auditoria(
        copropiedad_id=user.copropiedad_id, usuario_email=user.email,
        accion="conciliar", detalle=f"Extracto {extracto.periodo}",
    ))
    db.commit()
    db.refresh(extracto)
    return _payload(db, extracto)


@router.get("/conciliacion", response_model=schemas.ConciliacionOut)
def consultar(
    periodo: str | None = None,
    user: models.Usuario = Depends(_consulta),
    db: Session = Depends(get_db),
):
    extracto = obtener_extracto(db, user.copropiedad_id, periodo)
    return _payload(db, extracto)


@router.get("/bandeja", response_model=list[schemas.MovimientoOut])
def bandeja(
    periodo: str | None = None,
    user: models.Usuario = Depends(_consulta),
    db: Session = Depends(get_db),
):
    extracto = obtener_extracto(db, user.copropiedad_id, periodo)
    return [
        movimiento_to_dict(m)
        for m in extracto.movimientos
        if m.resultado and m.resultado.estado == "bad"
    ]


@router.post("/bandeja/{movimiento_id}/asignar", response_model=schemas.MovimientoOut)
def asignar(
    movimiento_id: int,
    datos: schemas.AsignarIn,
    user: models.Usuario = Depends(_contador),
    db: Session = Depends(get_db),
):
    """Asignación manual de un pendiente con justificación (RF-013); 'recordar' aplica RN-016."""
    mov = db.get(models.Movimiento, movimiento_id)
    if not mov or mov.extracto.copropiedad_id != user.copropiedad_id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Movimiento no encontrado.")

    r = mov.resultado or models.Resultado(movimiento_id=mov.id)
    destino = (datos.destino or "").strip()
    if not destino:
        raise HTTPException(status.HTTP_400_BAD_REQUEST,
                            "Escribe una justificación para asignar este movimiento.")

    unidad_id = None
    if destino.upper() == "OTRO":
        r.estado, r.unidad_id = "ok", None
        r.destino, r.concepto = "Otros ingresos (salón social)", "Ingreso no asociado a cuota"
        r.motivo = "Asignado manualmente por el contador."
    else:
        unidad = db.scalar(
            select(models.Unidad).where(
                models.Unidad.copropiedad_id == user.copropiedad_id,
                models.Unidad.numero == destino,
            )
        )
        if not unidad:
            raise HTTPException(status.HTTP_404_NOT_FOUND,
                                f"El apartamento {destino} no está registrado.")
        unidad_id = unidad.id
        r.estado, r.unidad_id = "ok", unidad.id
        r.destino = f"Apto {unidad.numero} · {unidad.propietario}"
        r.concepto, r.motivo = "Asignación manual", "Asignado manualmente por el contador con justificación."
    r.metodo = "manual"
    mov.resultado = r

    if datos.recordar and mov.referencia:
        clave = solo_digitos(mov.referencia) or mov.referencia
        aprendida = db.scalar(
            select(models.ReferenciaAprendida).where(
                models.ReferenciaAprendida.copropiedad_id == user.copropiedad_id,
                models.ReferenciaAprendida.referencia == clave,
            )
        )
        if not aprendida:
            aprendida = models.ReferenciaAprendida(
                copropiedad_id=user.copropiedad_id, referencia=clave
            )
            db.add(aprendida)
        aprendida.unidad_id, aprendida.concepto = unidad_id, r.concepto
        r.motivo += " Referencia recordada para futuros extractos (RN-016)."

    db.add(models.Auditoria(
        copropiedad_id=user.copropiedad_id, usuario_email=user.email,
        accion="asignar", detalle=f"Mov {mov.id} → {destino}" + (" (recordada)" if datos.recordar else ""),
    ))
    db.commit()
    db.refresh(mov)
    return movimiento_to_dict(mov)
