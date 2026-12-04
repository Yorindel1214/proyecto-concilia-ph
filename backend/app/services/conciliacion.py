"""Motor de conciliación bancaria (RF-007 a RF-013, RN-001 a RN-005, RN-016, RN-017).

Reproduce fielmente la lógica validada en el prototipo:
  1. Movimiento propio del banco (interés / cuota de manejo) → estado 'bank'.
  2. Egreso (valor < 0) → proveedor por referencia; si no hay, a la bandeja.
  3. Referencia aprendida (memoria de asignaciones manuales, RN-016).
  4. Ingreso de alquiler del salón social → bandeja (no es cuota).
  5. Referencia con 'APTO N' explícito → unidad N.
  6. Referencia numérica → cédula o NIT; si es compartida por una inmobiliaria,
     se desambigua por el valor. Lo que no cuadra va a la bandeja.
"""
import re
from dataclasses import dataclass
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models


def solo_digitos(texto: str) -> str:
    return re.sub(r"\D", "", texto or "")


def apto_en_referencia(texto: str) -> str | None:
    m = re.search(r"APTO\s*(\d+)", texto or "", re.IGNORECASE)
    return m.group(1) if m else None


@dataclass
class Clasificacion:
    estado: str                 # ok | warn | bad | bank
    unidad_id: int | None
    numero: str | None
    destino: str
    concepto: str
    motivo: str
    metodo: str = "auto"


def clasificar(mov: models.Movimiento, unidades, proveedores, aprendidas) -> Clasificacion:
    desc = (mov.descripcion or "").upper()
    ref = mov.referencia or ""
    dref = solo_digitos(ref)

    # 1. Movimiento propio del banco
    if not ref and ("INTERES" in desc or "CUOTA MANEJO" in desc):
        return Clasificacion(
            "bank", None, None, "Movimiento del banco", "",
            "Rendimiento o cobro del banco; no corresponde a un propietario ni proveedor.",
        )

    # 2. Egreso → proveedor
    if mov.valor < 0:
        prov = next((p for p in proveedores if p.referencia == dref), None)
        if prov:
            return Clasificacion(
                "ok", None, None, f"Proveedor: {prov.nombre}", prov.concepto,
                f"NIT/referencia {ref} coincide con un proveedor registrado.",
            )
        return Clasificacion(
            "bad", None, None, "", "",
            f"Egreso sin proveedor registrado para la referencia {ref}.",
        )

    # 3. Referencia aprendida (RN-016): precede a las reglas automáticas de ingreso
    if dref and dref in aprendidas:
        ap = aprendidas[dref]
        if ap.unidad_id:
            u = next((x for x in unidades if x.id == ap.unidad_id), None)
            if u:
                return Clasificacion(
                    "ok", u.id, u.numero, f"Apto {u.numero} · {u.propietario}",
                    ap.concepto or "Asignación recordada",
                    f"Referencia {ref} aprendida de una asignación anterior (RN-016).", "auto",
                )
        return Clasificacion(
            "ok", None, None, "Otros ingresos", ap.concepto or "Ingreso no asociado a cuota",
            f"Referencia {ref} aprendida como otro concepto (RN-016).", "auto",
        )

    # 4. Alquiler del salón social → bandeja
    if "ALQUILER" in desc or "SALON" in desc:
        return Clasificacion(
            "bad", None, None, "", "",
            "Ingreso que no corresponde a una cuota (alquiler del salón social). "
            "Requiere decisión del contador.",
        )

    # 5. Referencia con APTO explícito
    numero = apto_en_referencia(ref)
    if numero:
        u = next((x for x in unidades if x.numero == numero), None)
        if u:
            concepto = "Cuota extraordinaria" if "EXTRA" in desc else "Cuota de administración"
            return Clasificacion(
                "ok", u.id, u.numero, f"Apto {u.numero} · {u.propietario}", concepto,
                f"La referencia indica el apartamento {numero}.",
            )
        return Clasificacion(
            "bad", None, None, "", "",
            f"La referencia menciona el Apto {numero}, que no está registrado.",
        )

    # 6. Referencia numérica → cédula o NIT (incl. inmobiliaria compartida)
    coincidencias = [u for u in unidades if u.referencia == dref]
    if len(coincidencias) == 1:
        u = coincidencias[0]
        concepto = "Cuota + mora" if mov.valor > u.cuota else "Cuota de administración"
        motivo = (
            f"Referencia de inmobiliaria ({ref})."
            if u.tipo_ref == "NIT" else f"Cédula registrada ({ref})."
        )
        return Clasificacion("ok", u.id, u.numero, f"Apto {u.numero} · {u.propietario}", concepto, motivo)

    if len(coincidencias) > 1:
        por_monto = [u for u in coincidencias if u.cuota == mov.valor]
        if len(por_monto) == 1:
            u = por_monto[0]
            return Clasificacion(
                "warn", u.id, u.numero, f"Apto {u.numero} · {u.propietario}",
                "Cuota de administración",
                f"Referencia compartida por la inmobiliaria ({ref}) para {len(coincidencias)} "
                f"apartamentos; se resolvió por el valor (cuota del Apto {u.numero}).",
            )
        return Clasificacion(
            "bad", None, None, "", "",
            f"Referencia {ref} asociada a {len(coincidencias)} apartamentos y el valor no "
            "coincide con una sola cuota. Requiere decisión.",
        )

    return Clasificacion(
        "bad", None, None, "", "",
        f"La referencia {ref} no coincide con ninguna cédula, NIT ni referencia registrada.",
    )


def _contexto(db: Session, copropiedad_id: int):
    unidades = db.scalars(
        select(models.Unidad).where(models.Unidad.copropiedad_id == copropiedad_id)
    ).all()
    proveedores = db.scalars(
        select(models.Proveedor).where(models.Proveedor.copropiedad_id == copropiedad_id)
    ).all()
    aprendidas = {
        a.referencia: a
        for a in db.scalars(
            select(models.ReferenciaAprendida).where(
                models.ReferenciaAprendida.copropiedad_id == copropiedad_id
            )
        ).all()
    }
    return unidades, proveedores, aprendidas


def conciliar_extracto(db: Session, extracto: models.Extracto) -> dict:
    """Recalcula y persiste el resultado de cada movimiento del extracto."""
    unidades, proveedores, aprendidas = _contexto(db, extracto.copropiedad_id)
    for mov in extracto.movimientos:
        c = clasificar(mov, unidades, proveedores, aprendidas)
        if mov.resultado is None:
            mov.resultado = models.Resultado(movimiento_id=mov.id)
        r = mov.resultado
        r.estado, r.unidad_id = c.estado, c.unidad_id
        r.destino, r.concepto, r.motivo, r.metodo = c.destino, c.concepto, c.motivo, c.metodo
    db.commit()
    return resumen(db, extracto)


def resumen(db: Session, extracto: models.Extracto) -> dict:
    movs = extracto.movimientos
    total = len(movs)
    conciliables = [m for m in movs if m.resultado and m.resultado.estado != "bank"]
    identificados = [m for m in movs if m.resultado and m.resultado.estado in ("ok", "warn")]
    bandeja = [m for m in movs if m.resultado and m.resultado.estado == "bad"]
    pct = round(len(identificados) / len(conciliables) * 100) if conciliables else 0

    abonos = sum(m.valor for m in movs if m.valor > 0)
    cargos = sum(m.valor for m in movs if m.valor < 0)
    calculado = extracto.saldo_anterior + abonos + cargos
    cuadra = abs(calculado - extracto.saldo_final) < 1

    return {
        "periodo": extracto.periodo,
        "total": total,
        "identificados": len(identificados),
        "en_bandeja": len(bandeja),
        "porcentaje": pct,
        "meta_cumplida": pct >= 90,
        "cuadre": {
            "saldo_anterior": extracto.saldo_anterior,
            "abonos": abonos,
            "cargos": abs(cargos),
            "calculado": calculado,
            "saldo_final": extracto.saldo_final,
            "cuadra": cuadra,
            "diferencia": calculado - extracto.saldo_final,
        },
    }
