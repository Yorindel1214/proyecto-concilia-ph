"""Modelo de datos de CONCILIA PH (DAT-* de DOC-04).

Entidades del núcleo del MVP:
  Copropiedad 1─* Unidad / Inmobiliaria / Proveedor / Usuario / Extracto
  Extracto 1─* Movimiento 1─1 Resultado
  ReferenciaAprendida: memoria de asignaciones manuales (RN-016).
"""
from datetime import date, datetime, timezone

from sqlalchemy import (
    Boolean, Date, DateTime, ForeignKey, Integer, Numeric, String, Text, UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Copropiedad(Base):
    __tablename__ = "copropiedad"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(160))
    nit: Mapped[str] = mapped_column(String(40), default="")

    unidades: Mapped[list["Unidad"]] = relationship(back_populates="copropiedad")


class Usuario(Base):
    """ACT-01..04. rol ∈ {admin, contador, revisor, residente}."""
    __tablename__ = "usuario"

    id: Mapped[int] = mapped_column(primary_key=True)
    copropiedad_id: Mapped[int] = mapped_column(ForeignKey("copropiedad.id"))
    nombre: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(160), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(200))
    rol: Mapped[str] = mapped_column(String(20))
    # Para el rol residente: el apartamento que puede consultar.
    unidad_id: Mapped[int | None] = mapped_column(ForeignKey("unidad.id"), nullable=True)
    activo: Mapped[bool] = mapped_column(Boolean, default=True)


class Unidad(Base):
    """Apartamento con su propietario, pagador y referencia de pago registrada."""
    __tablename__ = "unidad"

    id: Mapped[int] = mapped_column(primary_key=True)
    copropiedad_id: Mapped[int] = mapped_column(ForeignKey("copropiedad.id"))
    numero: Mapped[str] = mapped_column(String(10), index=True)
    propietario: Mapped[str] = mapped_column(String(120))
    documento: Mapped[str] = mapped_column(String(40))
    pagador: Mapped[str] = mapped_column(String(120))
    tipo_ref: Mapped[str] = mapped_column(String(8))          # CC | NIT
    referencia: Mapped[str] = mapped_column(String(40), index=True)  # solo dígitos
    cuota: Mapped[int] = mapped_column(Integer)

    copropiedad: Mapped["Copropiedad"] = relationship(back_populates="unidades")

    __table_args__ = (UniqueConstraint("copropiedad_id", "numero", name="uq_unidad_numero"),)


class Inmobiliaria(Base):
    """Catálogo: una referencia administra varios apartamentos (RN-016)."""
    __tablename__ = "inmobiliaria"

    id: Mapped[int] = mapped_column(primary_key=True)
    copropiedad_id: Mapped[int] = mapped_column(ForeignKey("copropiedad.id"))
    razon_social: Mapped[str] = mapped_column(String(160))
    nit: Mapped[str] = mapped_column(String(40))
    referencia: Mapped[str] = mapped_column(String(40))
    apartamentos: Mapped[str] = mapped_column(String(200), default="")


class Proveedor(Base):
    __tablename__ = "proveedor"

    id: Mapped[int] = mapped_column(primary_key=True)
    copropiedad_id: Mapped[int] = mapped_column(ForeignKey("copropiedad.id"))
    nombre: Mapped[str] = mapped_column(String(160))
    tipo_doc: Mapped[str] = mapped_column(String(8))   # NIT | CC
    documento: Mapped[str] = mapped_column(String(40))
    referencia: Mapped[str] = mapped_column(String(40), index=True)
    concepto: Mapped[str] = mapped_column(String(160))


class Extracto(Base):
    __tablename__ = "extracto"

    id: Mapped[int] = mapped_column(primary_key=True)
    copropiedad_id: Mapped[int] = mapped_column(ForeignKey("copropiedad.id"))
    periodo: Mapped[str] = mapped_column(String(7), index=True)   # YYYY/MM
    archivo: Mapped[str] = mapped_column(String(200), default="")
    saldo_anterior: Mapped[int] = mapped_column(Integer)
    saldo_final: Mapped[int] = mapped_column(Integer)

    movimientos: Mapped[list["Movimiento"]] = relationship(
        back_populates="extracto", order_by="Movimiento.orden"
    )

    __table_args__ = (UniqueConstraint("copropiedad_id", "periodo", name="uq_extracto_periodo"),)


class Movimiento(Base):
    __tablename__ = "movimiento"

    id: Mapped[int] = mapped_column(primary_key=True)
    extracto_id: Mapped[int] = mapped_column(ForeignKey("extracto.id"))
    orden: Mapped[int] = mapped_column(Integer)
    fecha: Mapped[date] = mapped_column(Date)
    descripcion: Mapped[str] = mapped_column(String(200))
    referencia: Mapped[str] = mapped_column(String(60), default="")
    valor: Mapped[int] = mapped_column(Integer)  # positivo = abono, negativo = cargo

    extracto: Mapped["Extracto"] = relationship(back_populates="movimientos")
    resultado: Mapped["Resultado | None"] = relationship(
        back_populates="movimiento", uselist=False, cascade="all, delete-orphan"
    )


class Resultado(Base):
    """Resultado del cruce de un movimiento (estado ∈ ok|warn|bad|bank)."""
    __tablename__ = "resultado"

    id: Mapped[int] = mapped_column(primary_key=True)
    movimiento_id: Mapped[int] = mapped_column(ForeignKey("movimiento.id"), unique=True)
    estado: Mapped[str] = mapped_column(String(8))
    unidad_id: Mapped[int | None] = mapped_column(ForeignKey("unidad.id"), nullable=True)
    destino: Mapped[str] = mapped_column(String(200), default="")
    concepto: Mapped[str] = mapped_column(String(120), default="")
    motivo: Mapped[str] = mapped_column(Text, default="")
    metodo: Mapped[str] = mapped_column(String(10), default="auto")  # auto | manual

    movimiento: Mapped["Movimiento"] = relationship(back_populates="resultado")
    unidad: Mapped["Unidad | None"] = relationship()


class ReferenciaAprendida(Base):
    """Memoria de referencias asignadas manualmente para futuros extractos (RN-016)."""
    __tablename__ = "referencia_aprendida"

    id: Mapped[int] = mapped_column(primary_key=True)
    copropiedad_id: Mapped[int] = mapped_column(ForeignKey("copropiedad.id"))
    referencia: Mapped[str] = mapped_column(String(60), index=True)
    unidad_id: Mapped[int | None] = mapped_column(ForeignKey("unidad.id"), nullable=True)
    concepto: Mapped[str] = mapped_column(String(120), default="")

    __table_args__ = (
        UniqueConstraint("copropiedad_id", "referencia", name="uq_ref_aprendida"),
    )


class Auditoria(Base):
    """Bitácora de acciones sensibles (RF-024)."""
    __tablename__ = "auditoria"

    id: Mapped[int] = mapped_column(primary_key=True)
    copropiedad_id: Mapped[int] = mapped_column(ForeignKey("copropiedad.id"))
    usuario_email: Mapped[str] = mapped_column(String(160))
    accion: Mapped[str] = mapped_column(String(80))
    detalle: Mapped[str] = mapped_column(Text, default="")
    creado: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
