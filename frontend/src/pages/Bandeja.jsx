import { useEffect, useState } from "react";
import { api, fmt } from "../api.js";
import { useAuth } from "../auth.jsx";
import { ErrorMsg, Cargando } from "../components.jsx";

export default function Bandeja() {
  const { user } = useAuth();
  const esContador = user.rol === "contador";
  const [items, setItems] = useState([]);
  const [unidades, setUnidades] = useState([]);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState("");
  const [sel, setSel] = useState({});       // movId -> destino
  const [rec, setRec] = useState({});        // movId -> recordar

  const cargar = () =>
    Promise.all([api.bandeja(), api.unidades().catch(() => [])])
      .then(([b, u]) => { setItems(b); setUnidades(u); })
      .catch((e) => setError(e.message))
      .finally(() => setCargando(false));

  useEffect(() => { cargar(); }, []);

  const asignar = async (mov) => {
    const destino = sel[mov.id];
    if (!destino) { setError("Selecciona un apartamento o concepto."); return; }
    setError("");
    try {
      await api.asignar(mov.id, destino, !!rec[mov.id]);
      await cargar();
    } catch (e) {
      setError(e.message);
    }
  };

  if (cargando) return <Cargando />;

  return (
    <>
      <h2>Bandeja de pendientes</h2>
      <p className="lead">
        Movimientos que el sistema no pudo asignar con certeza. El contador decide a qué apartamento o
        concepto corresponden; al marcar «Recordar referencia», el próximo extracto los identificará
        automáticamente (RN-016).
      </p>
      <ErrorMsg error={error} />

      {items.length === 0 && (
        <div className="nota">
          No hay movimientos pendientes. Si aún no has conciliado, hazlo primero en la pestaña
          <b> Conciliación</b>.
        </div>
      )}

      {items.map((m) => (
        <div className="card" key={m.id}>
          <b>{m.fecha} · {m.descripcion}</b> — {fmt(m.valor)}{" "}
          <span className="mini">(ref: {m.referencia || "—"})</span>
          <div className="nota" style={{ margin: "8px 0" }}>{m.resultado?.motivo}</div>
          {esContador ? (
            <div className="asig">
              <span>Asignar a:</span>
              <select value={sel[m.id] || ""} onChange={(e) => setSel({ ...sel, [m.id]: e.target.value })}>
                <option value="">— Apartamento —</option>
                {unidades.map((u) => (
                  <option key={u.numero} value={u.numero}>Apto {u.numero} · {u.propietario}</option>
                ))}
                <option value="OTRO">Otro concepto (salón social / otros ingresos)</option>
              </select>
              <label className="chk">
                <input type="checkbox" checked={!!rec[m.id]}
                  onChange={(e) => setRec({ ...rec, [m.id]: e.target.checked })} /> Recordar esta referencia
              </label>
              <button className="btn sec" onClick={() => asignar(m)}>Asignar</button>
            </div>
          ) : (
            <p className="mini">Solo el contador puede asignar los movimientos de la bandeja.</p>
          )}
        </div>
      ))}
    </>
  );
}
