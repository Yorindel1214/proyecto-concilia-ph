"""Carga de datos ficticios del Edificio Torres del Poblado PH (septiembre 2026).

Datos anonimizados/ficticios (Ley 1581 de 2012). Son los mismos del prototipo validado.
"""
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models
from app.core.security import hash_password

# número, propietario, documento, pagador, tipo_ref, referencia (dígitos), cuota
UNIDADES = [
    ("101", "Martha Lucía Gómez Restrepo", "CC 43.567.890", "Martha Lucía Gómez Restrepo", "CC", "43567890", 380000),
    ("102", "Jorge Iván Cardona Vélez", "CC 70.512.345", "Jorge Iván Cardona Vélez", "CC", "70512345", 320000),
    ("103", "Beatriz Elena Osorio Mejía", "CC 42.890.123", "Beatriz Elena Osorio Mejía", "CC", "42890123", 320000),
    ("104", "Luis Fernando Montoya Cano", "CC 98.456.789", "Luis Fernando Montoya Cano", "CC", "98456789", 380000),
    ("201", "Valentina Ríos Aristizábal", "CC 1.020.456.123", "Valentina Ríos Aristizábal", "CC", "1020456123", 380000),
    ("202", "Hernán Darío Salazar Toro", "CC 8.345.678", "Hernán Darío Salazar Toro", "CC", "8345678", 320000),
    ("203", "Andrés Felipe Jaramillo Gil", "CC 98.543.210", "Andrés Felipe Jaramillo Gil", "CC", "98543210", 320000),
    ("204", "Camila Andrea Bedoya López", "CC 1.037.645.892", "Camila Andrea Bedoya López", "CC", "1037645892", 380000),
    ("301", "Inversiones Santa Fe S.A.S.", "NIT 900.112.233-4", "Inmobiliaria El Poblado S.A.S.", "NIT", "9004521893", 380000),
    ("302", "Gloria Patricia Duque Mesa", "CC 32.456.781", "Gloria Patricia Duque Mesa", "CC", "32456781", 320000),
    ("303", "Rodrigo Alberto Botero Soto", "CC 71.654.321", "Rodrigo Alberto Botero Soto", "CC", "71654321", 320000),
    ("304", "Claudia Milena Franco Hoyos", "CC 43.987.654", "Claudia Milena Franco Hoyos", "CC", "43987654", 380000),
    ("401", "Óscar Javier Pérez Londoño", "CC 71.234.567", "Óscar Javier Pérez Londoño", "CC", "71234567", 380000),
    ("402", "Juan Camilo Echeverri Mora", "CC 71.789.456", "Juan Camilo Echeverri Mora", "CC", "71789456", 320000),
    ("403", "Natalia Andrea Ramírez Cruz", "CC 1.036.612.345", "Natalia Andrea Ramírez Cruz", "CC", "1036612345", 320000),
    ("404", "Germán Alonso Uribe Ángel", "CC 70.987.123", "Arrendamientos Antioquia Ltda.", "NIT", "8909123451", 380000),
    ("501", "Isabel Cristina Villa Posada", "CC 42.123.987", "Isabel Cristina Villa Posada", "CC", "42123987", 380000),
    ("502", "Sandra Milena Castaño Ortiz", "CC 43.876.543", "Sandra Milena Castaño Ortiz", "CC", "43876543", 320000),
    ("503", "Mauricio Alejandro Henao Gil", "CC 98.765.432", "Mauricio Alejandro Henao Gil", "CC", "98765432", 320000),
    ("504", "Santiago Alejandro Zapata", "CC 1.017.234.890", "Santiago Alejandro Zapata", "CC", "1017234890", 380000),
    ("601", "Patrimonio Autónomo Torre 6", "NIT 830.054.123-9", "Gestión Inmobiliaria Aburrá S.A.S.", "NIT", "9007891234", 380000),
    ("602", "Diana Carolina Morales Ruiz", "CC 43.210.987", "Inmobiliaria El Poblado S.A.S.", "NIT", "9004521893", 320000),
    ("603", "Diego Alejandro Álvarez León", "CC 8.123.456", "Arrendamientos Antioquia Ltda.", "NIT", "8909123451", 320000),
    ("604", "Mariana Isabel Arango Velásquez", "CC 1.128.456.789", "Mariana Isabel Arango Velásquez", "CC", "1128456789", 380000),
]

INMOBILIARIAS = [
    ("Inmobiliaria El Poblado S.A.S.", "900.452.189-3", "9004521893", "Apto 301 ($380.000), Apto 602 ($320.000)"),
    ("Arrendamientos Antioquia Ltda.", "890.912.345-1", "8909123451", "Apto 404 ($380.000), Apto 603 ($320.000)"),
    ("Gestión Inmobiliaria Aburrá S.A.S.", "900.789.123-4", "9007891234", "Apto 601 ($380.000)"),
]

# nombre, tipo_doc, documento, referencia, concepto
PROVEEDORES = [
    ("Seguridad Atlas Ltda.", "NIT", "860.002.456-1", "8600024561", "Servicio de vigilancia"),
    ("Aseo y Mantenimiento Brillo S.A.S.", "NIT", "900.318.745-2", "9003187452", "Aseo y mantenimiento zonas comunes"),
    ("Empresas Públicas de Medellín (EPM)", "NIT", "890.904.996-1", "8909049961", "Servicios públicos zonas comunes"),
    ("Ascensores Antioquia S.A.S.", "NIT", "811.023.456-7", "8110234567", "Mantenimiento preventivo ascensores"),
    ("Seguros Generales Suramericana", "NIT", "890.903.407-9", "8909034079", "Póliza áreas comunes"),
    ("Operador PILA Seguridad Social", "NIT", "830.065.432-1", "8300654321", "Aportes seguridad social"),
    ("Piscinas y Químicos del Valle S.A.S.", "NIT", "900.654.987-3", "9006549873", "Mantenimiento piscina"),
    ("Fumigaciones y Jardines Eco S.A.S.", "NIT", "901.112.233-4", "9011122334", "Fumigación y jardinería"),
    ("Carlos Andrés Ruiz Mejía", "CC", "71.345.678", "71345678", "Honorarios Representante Legal / Admin."),
]

# fecha(YYYY/MM/DD), descripción, referencia, valor
MOVIMIENTOS = [
    ("2026/09/02", "CONSIGNACION CORRESPONSAL CB APTO 103", "APTO 103", 320000),
    ("2026/09/02", "CONSIGNACION CORRESPONSAL CB APTO 202", "APTO 202", 320000),
    ("2026/09/02", "TRANSFERENCIA DESDE NEQUI", "1037645892", 380000),
    ("2026/09/02", "PAGO PSE ADMINISTRACION", "9004521893", 380000),
    ("2026/09/02", "CONSIGNACION CORRESPONSAL CB APTO 302", "APTO 302", 320000),
    ("2026/09/02", "TRANSFERENCIA DESDE NEQUI", "1017234890", 380000),
    ("2026/09/02", "ABONO INTERESES AHORROS", "", 3707),
    ("2026/09/03", "TRANSFERENCIA CTA SUC VIRTUAL", "71789456", 320000),
    ("2026/09/03", "TRANSFERENCIA CTA SUC VIRTUAL", "8909123451", 380000),
    ("2026/09/03", "CONSIGNACION CORRESPONSAL CB APTO 503", "APTO 503", 320000),
    ("2026/09/04", "CONSIGNACION CORRESPONSAL CB APTO 501", "APTO 501", 380000),
    ("2026/09/05", "CONSIGNACION CORRESPONSAL CB APTO 303", "APTO 303", 320000),
    ("2026/09/05", "CONSIGNACION CORRESPONSAL CB APTO 401", "APTO 401", 380000),
    ("2026/09/05", "TRANSFERENCIA CTA SUC VIRTUAL", "43876543", 320000),
    ("2026/09/05", "VIGILANCIA PAGO PSE SEGURIDAD ATLAS LTDA", "8600024561", -9800000),
    ("2026/09/05", "PAGO PSE ASEO Y MANTENIMIENTO BRILLO SAS", "9003187452", -3200000),
    ("2026/09/08", "TRANSFERENCIA DESDE NEQUI", "1128456789", 380000),
    ("2026/09/08", "ABONO INTERESES AHORROS", "", 3478),
    ("2026/09/09", "TRANSFERENCIA DESDE NEQUI", "43567890", 380000),
    ("2026/09/09", "PAGO PSE ADMINISTRACION", "9004521893", 320000),
    ("2026/09/09", "PAGO PSE EPM SERVICIOS ZONAS COMUNES", "8909049961", -2146380),
    ("2026/09/10", "CONSIGNACION CORRESPONSAL CB APTO 104", "APTO 104", 380000),
    ("2026/09/11", "TRANSFERENCIA CTA SUC VIRTUAL MORA", "98543210", 348400),
    ("2026/09/12", "CONSIGNACION CORRESPONSAL CB APTO 102", "APTO 102", 320000),
    ("2026/09/12", "CONSIGNACION CORRESPONSAL CB APTO 304", "APTO 304", 380000),
    ("2026/09/12", "TRANSFERENCIA CTA SUC VIRTUAL ASCENSORES ANTIOQUIA", "8110234567", -1450000),
    ("2026/09/14", "TRANSFERENCIA DESDE NEQUI ALQUILER SALON SOCIAL", "1037645892", 150000),
    ("2026/09/15", "PAGO PSE ADMINISTRACION", "98543210", 320000),
    ("2026/09/15", "TRANSFERENCIA DESDE NEQUI", "1036612345", 320000),
    ("2026/09/15", "ABONO INTERESES AHORROS", "", 2386),
    ("2026/09/16", "PAGO PSE POLIZA ZONAS COMUNES SEGUROS", "8909034079", -865000),
    ("2026/09/17", "CONSIGNACION CORRESPONSAL CB APTO 304 ABONO", "APTO 304", 200000),
    ("2026/09/18", "TRANSFERENCIA CTA SUC VIRTUAL", "8909123451", 320000),
    ("2026/09/19", "PAGO PSE PILA SEGURIDAD SOCIAL", "8300654321", -1187500),
    ("2026/09/21", "CONSIGNACION CORRESPONSAL CB CUOTA EXTRA FACHADA 601", "APTO 601", 250000),
    ("2026/09/22", "PAGO PSE ADMINISTRACION", "9007891234", 380000),
    ("2026/09/22", "ABONO INTERESES AHORROS", "", 3179),
    ("2026/09/23", "TRANSFERENCIA CTA SUC VIRTUAL MANTENIMIENTO PISCINA", "9006549873", -780000),
    ("2026/09/25", "TRANSFERENCIA CTA SUC VIRTUAL FUMIGACION Y JARDINES", "9011122334", -420000),
    ("2026/09/26", "TRANSFERENCIA DESDE NEQUI", "1020456123", 380000),
    ("2026/09/28", "TRANSFERENCIA CTA SUC VIRTUAL HONORARIOS ADMINISTRADOR", "71345678", -3500000),
    ("2026/09/29", "CONSIGNACION CORRESPONSAL CB APTO 304 SALDO", "APTO 304", 180000),
    ("2026/09/29", "ABONO INTERESES AHORROS", "", 3060),
    ("2026/09/30", "COBRO CUOTA MANEJO CUENTA", "", -18900),
]

SALDO_ANTERIOR = 18450000
SALDO_FINAL = 4626430

# Usuarios de prueba (contraseñas solo para el entorno local de demostración).
USUARIOS = [
    ("Administrador de prueba", "admin@concilia.test", "admin123", "admin", None),
    ("Contador de prueba", "contador@concilia.test", "contador123", "contador", None),
    ("Revisor de prueba", "revisor@concilia.test", "revisor123", "revisor", None),
    ("Residente Apto 204", "residente@concilia.test", "residente123", "residente", "204"),
]


def _fecha(txt: str) -> date:
    y, m, d = (int(x) for x in txt.split("/"))
    return date(y, m, d)


def seed_si_vacio(db: Session) -> None:
    if db.scalar(select(models.Copropiedad).limit(1)):
        return

    copro = models.Copropiedad(nombre="Edificio Torres del Poblado PH", nit="901.234.567-8")
    db.add(copro)
    db.flush()

    unidades_por_numero: dict[str, models.Unidad] = {}
    for numero, prop, doc, pagador, tipo, ref, cuota in UNIDADES:
        u = models.Unidad(
            copropiedad_id=copro.id, numero=numero, propietario=prop, documento=doc,
            pagador=pagador, tipo_ref=tipo, referencia=ref, cuota=cuota,
        )
        db.add(u)
        unidades_por_numero[numero] = u

    for rs, nit, ref, aptos in INMOBILIARIAS:
        db.add(models.Inmobiliaria(
            copropiedad_id=copro.id, razon_social=rs, nit=nit, referencia=ref, apartamentos=aptos
        ))

    for nom, tipo, doc, ref, con in PROVEEDORES:
        db.add(models.Proveedor(
            copropiedad_id=copro.id, nombre=nom, tipo_doc=tipo, documento=doc,
            referencia=ref, concepto=con,
        ))

    extracto = models.Extracto(
        copropiedad_id=copro.id, periodo="2026/09",
        archivo="Movimiento Bancario - Edificio Torres del Poblado PH.pdf",
        saldo_anterior=SALDO_ANTERIOR, saldo_final=SALDO_FINAL,
    )
    db.add(extracto)
    db.flush()
    for i, (f, desc, ref, valor) in enumerate(MOVIMIENTOS):
        db.add(models.Movimiento(
            extracto_id=extracto.id, orden=i, fecha=_fecha(f),
            descripcion=desc, referencia=ref, valor=valor,
        ))

    db.flush()
    for nombre, email, pwd, rol, num_unidad in USUARIOS:
        unidad = unidades_por_numero.get(num_unidad) if num_unidad else None
        db.add(models.Usuario(
            copropiedad_id=copro.id, nombre=nombre, email=email,
            hashed_password=hash_password(pwd), rol=rol,
            unidad_id=unidad.id if unidad else None,
        ))

    db.commit()
