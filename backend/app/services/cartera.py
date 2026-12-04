"""Cálculo de cartera y estado de cuenta por unidad (RF-017).

Aplica los pagos conciliados (estado ok/warn con valor positivo) a la cuota del periodo.
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models


def _pagos_por_unidad(extracto: models.Extracto):
    pagos: dict[int, list[models.Movimiento]] = {}
    for mov in extracto.movimientos:
        r = mov.resultado
        if r and r.estado in ("ok", "warn") and r.unidad_id and mov.valor > 0:
            pagos.setdefault(r.unidad_id, []).append(mov)
    return pagos


def cartera(db: Session, extracto: models.Extracto) -> list[dict]:
    unidades = db.scalars(
        select(models.Unidad)
        .where(models.Unidad.copropiedad_id == extracto.copropiedad_id)
        .order_by(models.Unidad.numero)
    ).all()
    pagos = _pagos_por_unidad(extracto)
    filas = []
    for u in unidades:
        pagado = sum(m.valor for m in pagos.get(u.id, []))
        saldo = u.cuota - pagado
        filas.append({
            "numero": u.numero, "propietario": u.propietario, "cuota": u.cuota,
            "pagado": pagado, "saldo": saldo,
            "estado": "al_dia" if saldo <= 0 else "pendiente",
        })
    return filas


def estado_cuenta(db: Session, extracto: models.Extracto, numero: str) -> dict | None:
    u = db.scalar(
        select(models.Unidad).where(
            models.Unidad.copropiedad_id == extracto.copropiedad_id,
            models.Unidad.numero == numero,
        )
    )
    if not u:
        return None
    pagos = _pagos_por_unidad(extracto).get(u.id, [])
    pagado = sum(m.valor for m in pagos)
    saldo = u.cuota - pagado
    return {
        "numero": u.numero, "propietario": u.propietario, "cuota": u.cuota,
        "pagado": pagado, "saldo": saldo,
        "estado": "al_dia" if saldo <= 0 else "pendiente",
        "pagos": [
            {
                "fecha": m.fecha,
                "concepto": (m.resultado.concepto or "Pago") if m.resultado else "Pago",
                "referencia": m.referencia or "—",
                "valor": m.valor,
            }
            for m in pagos
        ],
    }
