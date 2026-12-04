import { Kpi } from "../components.jsx";

export default function Inicio() {
  return (
    <>
      <h2>Flujo de conciliación bancaria</h2>
      <p className="lead">
        CONCILIA PH toma el extracto bancario de la copropiedad y cruza automáticamente cada
        movimiento con el propietario, la inmobiliaria o el proveedor correspondiente, dejando en una
        bandeja solo lo que requiere decisión humana. Datos ficticios del <em>Edificio Torres del
        Poblado PH</em> (septiembre de 2026).
      </p>

      <div className="kpis">
        <Kpi n="24" l="Apartamentos registrados" />
        <Kpi n="9" l="Proveedores registrados" />
        <Kpi n="44" l="Movimientos del extracto" />
        <Kpi n="Sep 2026" l="Periodo" tono="ok" />
      </div>

      <div className="card">
        <h3 style={{ marginTop: 0 }}>Los flujos del MVP</h3>
        <table>
          <tbody>
            <tr><th>#</th><th>Flujo</th><th>En esta versión</th></tr>
            <tr><td>1</td><td>Ingreso seguro por rol</td><td>Autenticación con correo y contraseña; el menú depende del rol (el residente solo ve su estado de cuenta).</td></tr>
            <tr><td>2</td><td>Datos base</td><td>Pestaña <b>Datos base</b>: apartamentos, inmobiliarias y proveedores.</td></tr>
            <tr><td>3</td><td>Conciliación del extracto</td><td>Pestaña <b>Conciliación</b>: identificación por apartamento, cédula, NIT y referencia compartida.</td></tr>
            <tr><td>4</td><td>Estado de cuenta</td><td>Pestaña <b>Estado de cuenta</b>: cuota, pagos aplicados y saldo por apartamento.</td></tr>
          </tbody>
        </table>
        <div className="nota" style={{ marginTop: 14 }}>
          Esta es la versión en código del MVP (React + FastAPI + PostgreSQL, arquitectura de DOC-04).
          Los movimientos del banco ya vienen cargados para centrarse en la lógica de conciliación.
        </div>
      </div>
    </>
  );
}
