import { useEffect, useState } from "react";
import { api, fmt } from "../api.js";
import { Kpi, ErrorMsg, Cargando } from "../components.jsx";

function Detalle({ cuenta }) {
  if (!cuenta) return null;
  return (
    <div className="card">
      <h3 style={{ marginTop: 0 }}>Apto {cuenta.numero} — {cuenta.propietario}</h3>
      <div className="kpis">
        <Kpi n={fmt(cuenta.cuota)} l="Cuota del periodo" />
        <Kpi n={fmt(cuenta.pagado)} l="Pagado (conciliado)" tono="ok" />
        <Kpi n={fmt(cuenta.saldo)} l="Saldo" tono={cuenta.saldo <= 0 ? "ok" : "bad"} />
      </div>
      <table>
        <thead><tr><th>Fecha</th><th>Concepto</th><th>Referencia</th><th className="num">Valor</th></tr></thead>
        <tbody>
          {cuenta.pagos.length === 0 && (
            <tr><td colSpan="4" className="mini">Sin pagos conciliados en el periodo.</td></tr>
          )}
          {cuenta.pagos.map((p, i) => (
            <tr key={i}><td>{p.fecha}</td><td>{p.concepto}</td><td className="mini">{p.referencia}</td><td className="num">{fmt(p.valor)}</td></tr>
          ))}
        </tbody>
      </table>
      {cuenta.saldo < 0 && (
        <div className="nota">El apartamento presenta saldo a favor (pagos superiores a la cuota del mes).</div>
      )}
    </div>
  );
}

export default function Cartera({ user }) {
  const esResidente = user.rol === "residente";
  const [filas, setFilas] = useState([]);
  const [numero, setNumero] = useState("");
  const [cuenta, setCuenta] = useState(null);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (esResidente) {
      api.miCuenta().then(setCuenta).catch((e) => setError(e.message)).finally(() => setCargando(false));
    } else {
      api.cartera().then(setFilas).catch((e) => setError(e.message)).finally(() => setCargando(false));
    }
  }, []);

  const verApto = (num) => {
    setNumero(num);
    setCuenta(null);
    if (num) api.estadoCuenta(num).then(setCuenta).catch((e) => setError(e.message));
  };

  if (cargando) return <Cargando />;

  if (esResidente) {
    return (
      <>
        <h2>Mi estado de cuenta</h2>
        <p className="lead">Consulta tu cuota, los pagos aplicados y tu saldo del periodo.</p>
        <ErrorMsg error={error} />
        {cuenta ? <Detalle cuenta={cuenta} /> : <div className="nota">Aún no hay conciliación del periodo.</div>}
      </>
    );
  }

  return (
    <>
      <h2>Estado de cuenta</h2>
      <p className="lead">
        Con los pagos conciliados, cada apartamento tiene su cartera al día. Selecciona un apartamento
        para ver el detalle.
      </p>
      <ErrorMsg error={error} />

      <div className="filtros">
        <span className="mini">Apartamento:</span>
        <select value={numero} onChange={(e) => verApto(e.target.value)}>
          <option value="">— Selecciona —</option>
          {filas.map((f) => (
            <option key={f.numero} value={f.numero}>Apto {f.numero} · {f.propietario}</option>
          ))}
        </select>
      </div>

      <Detalle cuenta={cuenta} />

      <div className="card">
        <h3 style={{ marginTop: 0 }}>Cartera de todas las unidades</h3>
        <table>
          <thead><tr><th>Apto</th><th>Propietario</th><th className="num">Cuota</th><th className="num">Pagado</th><th className="num">Saldo</th><th>Estado</th></tr></thead>
          <tbody>
            {filas.map((f) => (
              <tr key={f.numero}>
                <td>{f.numero}</td><td>{f.propietario}</td>
                <td className="num">{fmt(f.cuota)}</td>
                <td className="num">{fmt(f.pagado)}</td>
                <td className="num">{fmt(f.saldo)}</td>
                <td>
                  {f.estado === "al_dia"
                    ? <span className="tag t-ok">Al día</span>
                    : <span className="tag t-bad">Pendiente</span>}
                  {f.saldo < 0 && <span className="mini"> (saldo a favor)</span>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
