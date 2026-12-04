import { useEffect, useState } from "react";
import { api, fmt } from "../api.js";
import { useAuth } from "../auth.jsx";
import { Kpi, Tag, ErrorMsg, Cargando } from "../components.jsx";

const FILTROS = [
  ["todos", "Todos"],
  ["ok", "Identificados"],
  ["warn", "Referencia compartida"],
  ["bad", "En bandeja"],
  ["bank", "Del banco"],
];

export default function Conciliacion() {
  const { user } = useAuth();
  const esContador = user.rol === "contador";
  const [data, setData] = useState(null);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState("");
  const [filtro, setFiltro] = useState("todos");
  const [ejecutando, setEjecutando] = useState(false);

  const cargar = () =>
    api.conciliacion().then(setData).catch((e) => setError(e.message)).finally(() => setCargando(false));

  useEffect(() => { cargar(); }, []);

  const ejecutar = async () => {
    setError("");
    setEjecutando(true);
    try {
      setData(await api.ejecutarConciliacion());
    } catch (e) {
      setError(e.message);
    } finally {
      setEjecutando(false);
    }
  };

  if (cargando) return <Cargando />;

  const conciliado = data && data.movimientos.some((m) => m.resultado);
  const res = data?.resumen;

  return (
    <>
      <h2>Conciliación del extracto — {res?.periodo}</h2>
      <p className="lead">
        El contador carga el extracto del banco. El sistema normaliza cada referencia y la compara con
        las referencias de pago, las cédulas de los propietarios y los NIT de los proveedores.
      </p>
      <ErrorMsg error={error} />

      {!conciliado && (
        <div className="card" style={{ textAlign: "center" }}>
          <p>Extracto detectado: <b>Movimiento Bancario - Edificio Torres del Poblado PH.pdf</b> · 44 movimientos · periodo {res?.periodo}.</p>
          {esContador ? (
            <button className="btn" onClick={ejecutar} disabled={ejecutando}>
              {ejecutando ? "Conciliando…" : "▶ Cargar y conciliar extracto"}
            </button>
          ) : (
            <p className="mut">Aún no se ha ejecutado la conciliación. Debe hacerlo el contador.</p>
          )}
        </div>
      )}

      {conciliado && res && (
        <>
          <div className="kpis">
            <Kpi n={res.total} l="Movimientos" />
            <Kpi n={res.identificados} l="Identificados" tono="ok" />
            <Kpi n={res.en_bandeja} l="En bandeja" tono="bad" />
            <Kpi n={`${res.porcentaje}%`} l="Identificación (meta ≥ 90%)" tono={res.meta_cumplida ? "ok" : "warn"}>
              <div className="barra"><i style={{ width: `${res.porcentaje}%` }} /></div>
            </Kpi>
          </div>

          <div className="card" style={{ padding: "14px 18px" }}>
            <b>Cuadre del extracto (RF-011):</b>{" "}
            Saldo anterior {fmt(res.cuadre.saldo_anterior)} + abonos {fmt(res.cuadre.abonos)} − cargos{" "}
            {fmt(res.cuadre.cargos)} = {fmt(res.cuadre.calculado)} · saldo del extracto{" "}
            {fmt(res.cuadre.saldo_final)} →{" "}
            {res.cuadre.cuadra
              ? <span className="cuadre-ok">✔ Cuadra</span>
              : <span className="cuadre-bad">✖ Diferencia {fmt(res.cuadre.diferencia)}</span>}
          </div>

          {esContador && (
            <button className="btn sec" style={{ marginBottom: 12 }} onClick={ejecutar} disabled={ejecutando}>
              {ejecutando ? "Conciliando…" : "↻ Volver a conciliar"}
            </button>
          )}

          <div className="filtros">
            <span className="mini">Filtrar:</span>
            {FILTROS.map(([f, label]) => (
              <span key={f} className={`pill ${filtro === f ? "on" : ""}`} onClick={() => setFiltro(f)}>
                {label}
              </span>
            ))}
          </div>

          <div className="scroll">
            <table>
              <thead>
                <tr><th>Fecha</th><th>Descripción</th><th>Referencia</th><th className="num">Valor</th><th>Resultado del cruce</th></tr>
              </thead>
              <tbody>
                {data.movimientos
                  .filter((m) => filtro === "todos" || m.resultado?.estado === filtro)
                  .map((m) => (
                    <tr key={m.id}>
                      <td>{m.fecha}</td>
                      <td>{m.descripcion}<div className="mini">{m.resultado?.concepto}</div></td>
                      <td>{m.referencia || <span className="mini">—</span>}</td>
                      <td className="num">{fmt(m.valor)}</td>
                      <td>
                        {m.resultado && <Tag estado={m.resultado.estado} />}{" "}
                        {m.resultado?.destino && <b>{m.resultado.destino}</b>}
                        <div className="mini">{m.resultado?.motivo}</div>
                      </td>
                    </tr>
                  ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </>
  );
}
