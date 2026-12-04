# CONCILIA PH — MVP del núcleo (conciliación bancaria)

Versión en código del proyecto formativo **CONCILIA PH** (SENA – ADSO, Ficha 3314811).
Implementa el **flujo central**: cargar el extracto bancario de una copropiedad, cruzar cada
movimiento con propietarios, inmobiliarias y proveedores, dejar en una **bandeja** solo lo que
requiere decisión, y construir el **estado de cuenta** por apartamento.

Se construye con el stack documentado en **DOC-04-ARQ** y se apoya en la lógica validada en el
prototipo y en el diseño de **DOC-05-UXUI**.

> Datos ficticios/anonimizados del *Edificio Torres del Poblado PH* (Ley 1581 de 2012).

---

## Stack

| Capa | Tecnología |
|------|------------|
| Frontend | React 18 + Vite |
| Backend | Python 3.12 + FastAPI |
| Base de datos | PostgreSQL 16 |
| Autenticación | JWT (OAuth2 password) |
| Orquestación | Docker Compose |
| Pruebas | pytest |

Arquitectura: **monolito modular** (decisión DEC-01 de DOC-04). El backend separa núcleo
(`core`), modelos, esquemas, servicios (`conciliacion`, `cartera`) y routers por módulo.

---

## Cómo ejecutarlo (recomendado: Docker)

Requisitos: **Docker Desktop** en ejecución.

```powershell
cd "CODIGO CONCILIA PH"
docker compose up --build
```

Esto levanta tres servicios y **siembra los datos** automáticamente la primera vez:

- Frontend: <http://localhost:5173>
- API (documentación interactiva): <http://localhost:8000/docs>
- PostgreSQL: `localhost:5432`

Para detener: `Ctrl+C` y luego `docker compose down` (añade `-v` para borrar también la base de datos).

---

## Usuarios de demostración

En la pantalla de ingreso hay botones que rellenan estos usuarios con un clic:

| Rol | Correo | Contraseña | Qué puede hacer |
|-----|--------|-----------|------------------|
| Contador | `contador@concilia.test` | `contador123` | Conciliar, resolver la bandeja, ver todo |
| Administrador | `admin@concilia.test` | `admin123` | Consultar datos base y conciliación |
| Revisor | `revisor@concilia.test` | `revisor123` | Consultar (sin asignar) |
| Residente | `residente@concilia.test` | `residente123` | Solo su estado de cuenta (Apto 204) |

> Son credenciales de prueba para el entorno local de demostración; no usar en producción.

---

## Recorrido sugerido

1. Ingresa como **Contador**.
2. Ve a **Conciliación** y pulsa **«Cargar y conciliar extracto»**.
   - Resultado esperado: 44 movimientos, **37 identificados (97 %)**, **1 en bandeja** y el
     extracto **cuadra** exactamente en `$4.626.430` (RF-011).
3. Abre **Bandeja de pendientes**: queda el *alquiler del salón social*. Asígnalo como
   «Otro concepto» (puedes marcar **Recordar referencia** para aplicar RN-016).
4. Abre **Estado de cuenta**: revisa la cartera; el Apto 304 muestra tres pagos parciales.
5. Cierra sesión e ingresa como **Residente**: solo verás tu propio estado de cuenta.

---

## Lógica de conciliación (resumen)

Para cada movimiento del extracto, en orden:

1. **Banco** — interés o cuota de manejo sin referencia → no corresponde a nadie.
2. **Egreso** (valor negativo) → **proveedor** por referencia/NIT; si no existe, a la bandeja.
3. **Referencia aprendida** (RN-016) — asignaciones manuales recordadas de meses anteriores.
4. **Alquiler del salón social** → bandeja (no es cuota).
5. **`APTO N` explícito** en la referencia → apartamento N.
6. **Referencia numérica** → cédula o NIT; si una **inmobiliaria** comparte la referencia entre
   varios apartamentos, se **desambigua por el valor**. Lo que no cuadra va a la bandeja.

---

## Pruebas (backend)

```powershell
docker compose run --rm backend pytest
```

Las pruebas usan una base **SQLite** temporal y verifican: identificación del 97 %, cuadre exacto,
resolución de referencia compartida por monto, bandeja y asignación, control de acceso por rol y
suma de pagos parciales del Apto 304.

---

## Estructura

```
CODIGO CONCILIA PH/
├─ docker-compose.yml
├─ .env.example
├─ backend/
│  ├─ Dockerfile · requirements.txt · pytest.ini
│  ├─ app/
│  │  ├─ main.py · models.py · schemas.py · deps.py · seed.py
│  │  ├─ core/        (config, database, security)
│  │  ├─ services/    (conciliacion, cartera)
│  │  └─ routers/     (auth, datos_base, conciliacion, cartera)
│  └─ tests/
└─ frontend/
   ├─ Dockerfile · package.json · vite.config.js · index.html
   └─ src/
      ├─ main.jsx · App.jsx · api.js · auth.jsx · components.jsx · styles.css
      └─ pages/   (Login, Inicio, Conciliacion, Bandeja, Cartera, DatosBase)
```

---

## Alcance de esta versión

Es el **MVP del núcleo**: no implementa todavía los 26 requisitos funcionales completos
(carga directa del PDF, reportes exportables, administración de usuarios desde la interfaz,
notificaciones, etc.). Los movimientos del extracto vienen sembrados para concentrarse en la
lógica de conciliación, tal como se acordó con el instructor para la etapa de prototipo.
