"""Pruebas del núcleo: conciliación, cuadre, bandeja, asignación y roles."""


def test_login_incorrecto(client):
    r = client.post("/api/auth/login", data={"username": "contador@concilia.test", "password": "malo"})
    assert r.status_code == 401


def test_conciliacion_identifica_y_cuadra(client, auth_contador):
    r = client.post("/api/conciliacion/ejecutar", headers=auth_contador)
    assert r.status_code == 200, r.text
    res = r.json()["resumen"]
    # 44 movimientos, 37 identificados de 38 conciliables = 97 %, 1 en bandeja.
    assert res["total"] == 44
    assert res["identificados"] == 37
    assert res["en_bandeja"] == 1
    assert res["porcentaje"] == 97
    assert res["meta_cumplida"] is True
    # El extracto cuadra exactamente en el saldo final (RF-011).
    assert res["cuadre"]["cuadra"] is True
    assert res["cuadre"]["calculado"] == res["cuadre"]["saldo_final"] == 4626430


def test_referencia_compartida_se_resuelve_por_monto(client, auth_contador):
    client.post("/api/conciliacion/ejecutar", headers=auth_contador)
    r = client.get("/api/conciliacion", headers=auth_contador)
    movs = r.json()["movimientos"]
    # PSE ADMINISTRACION 9004521893 por $320.000 → Apto 602 (compartida con 301, por monto).
    compartida = [
        m for m in movs
        if m["referencia"] == "9004521893" and m["valor"] == 320000
    ]
    assert compartida and compartida[0]["resultado"]["estado"] == "warn"
    assert compartida[0]["resultado"]["numero"] == "602"


def test_bandeja_y_asignacion(client, auth_contador):
    client.post("/api/conciliacion/ejecutar", headers=auth_contador)
    bandeja = client.get("/api/bandeja", headers=auth_contador).json()
    assert len(bandeja) == 1  # alquiler del salón social
    mov = bandeja[0]
    assert "ALQUILER" in mov["descripcion"].upper()

    # Asignar como "otro ingreso" saca el movimiento de la bandeja.
    r = client.post(
        f"/api/bandeja/{mov['id']}/asignar",
        headers=auth_contador,
        json={"destino": "OTRO", "recordar": False},
    )
    assert r.status_code == 200
    assert r.json()["resultado"]["estado"] == "ok"
    assert client.get("/api/bandeja", headers=auth_contador).json() == []


def test_residente_solo_ve_su_cuenta(client, auth_contador, auth_residente):
    client.post("/api/conciliacion/ejecutar", headers=auth_contador)
    # Su propio apartamento: permitido.
    assert client.get("/api/cartera/204", headers=auth_residente).status_code == 200
    # Otro apartamento: prohibido.
    assert client.get("/api/cartera/101", headers=auth_residente).status_code == 403
    # No puede ejecutar la conciliación (no es su rol).
    assert client.post("/api/conciliacion/ejecutar", headers=auth_residente).status_code == 403


def test_cartera_apto_304_suma_pagos_parciales(client, auth_contador):
    client.post("/api/conciliacion/ejecutar", headers=auth_contador)
    cuenta = client.get("/api/cartera/304", headers=auth_contador).json()
    # 304 pagó en tres consignaciones (380.000 + 200.000 + 180.000 = 760.000).
    assert cuenta["pagado"] == 760000
    assert len(cuenta["pagos"]) == 3
