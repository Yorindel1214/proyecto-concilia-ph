"""Esquemas de entrada/salida de la API (Pydantic v2)."""
from datetime import date
from pydantic import BaseModel, ConfigDict


class LoginIn(BaseModel):
    email: str
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UsuarioOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nombre: str
    email: str
    rol: str
    unidad_id: int | None = None


class UnidadOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    numero: str
    propietario: str
    documento: str
    pagador: str
    tipo_ref: str
    referencia: str
    cuota: int


class InmobiliariaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    razon_social: str
    nit: str
    referencia: str
    apartamentos: str


class ProveedorOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nombre: str
    tipo_doc: str
    documento: str
    referencia: str
    concepto: str


class ResultadoOut(BaseModel):
    estado: str
    numero: str | None = None
    destino: str = ""
    concepto: str = ""
    motivo: str = ""
    metodo: str = "auto"


class MovimientoOut(BaseModel):
    id: int
    orden: int
    fecha: date
    descripcion: str
    referencia: str
    valor: int
    resultado: ResultadoOut | None = None


class AsignarIn(BaseModel):
    # numero de apartamento, o la palabra "OTRO" para ingresos no asociados a cuota
    destino: str
    recordar: bool = False


class CuadreOut(BaseModel):
    saldo_anterior: int
    abonos: int
    cargos: int
    calculado: int
    saldo_final: int
    cuadra: bool
    diferencia: int


class ResumenOut(BaseModel):
    periodo: str
    total: int
    identificados: int
    en_bandeja: int
    porcentaje: int
    meta_cumplida: bool
    cuadre: CuadreOut


class ConciliacionOut(BaseModel):
    resumen: ResumenOut
    movimientos: list[MovimientoOut]


class CarteraFilaOut(BaseModel):
    numero: str
    propietario: str
    cuota: int
    pagado: int
    saldo: int
    estado: str  # al_dia | pendiente


class PagoOut(BaseModel):
    fecha: date
    concepto: str
    referencia: str
    valor: int


class EstadoCuentaOut(BaseModel):
    numero: str
    propietario: str
    cuota: int
    pagado: int
    saldo: int
    estado: str
    pagos: list[PagoOut]
