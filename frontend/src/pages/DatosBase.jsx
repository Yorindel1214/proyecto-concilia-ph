import { useEffect, useState } from "react";
import { api, fmt } from "../api.js";
import { ErrorMsg, Cargando } from "../components.jsx";

export default function DatosBase() {
  const [unidades, setUnidades] = useState([]);
  const [inmo, setInmo] = useState([]);
  const [prov, setProv] = useState([]);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([api.unidades(), api.inmobiliarias(), api.proveedores()])
      .then(([u, i, p]) => { setUnidades(u); setInmo(i); setProv(p); })
      .catch((e) => setError(e.message))
      .finally(() => setCargando(false));
  }, []);

  if (cargando) return <Cargando />;

  return (
    <>
      <h2>Datos base de la copropiedad</h2>
      <p className="lead">Información registrada que alimenta el cruce automático de la conciliación.</p>
      <ErrorMsg error={error} />

      <div className="card">
        <h3 style={{ marginTop: 0 }}>Apartamentos, propietarios y referencias de pago</h3>
        <div className="scroll">
          <table>
            <thead><tr><th>Apto</th><th>Propietario titular</th><th>Documento</th><th>Pagador registrado</th><th>Referencia (CC/NIT)</th><th className="num">Cuota</th></tr></thead>
            <tbody>
              {unidades.map((u) => (
                <tr key={u.numero}>
                  <td>{u.numero}</td><td>{u.propietario}</td><td>{u.documento}</td>
                  <td>{u.pagador}</td><td>{u.tipo_ref} {u.referencia}</td>
                  <td className="num">{fmt(u.cuota)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="card">
        <h3 style={{ marginTop: 0 }}>Inmobiliarias (una referencia administra varios apartamentos)</h3>
        <table>
          <thead><tr><th>Razón social</th><th>NIT</th><th>Referencia</th><th>Apartamentos</th></tr></thead>
          <tbody>
            {inmo.map((i) => (
              <tr key={i.referencia}><td>{i.razon_social}</td><td>{i.nit}</td><td>{i.referencia}</td><td>{i.apartamentos}</td></tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="card">
        <h3 style={{ marginTop: 0 }}>Proveedores</h3>
        <table>
          <thead><tr><th>Proveedor</th><th>NIT / Cédula</th><th>Referencia</th><th>Concepto</th></tr></thead>
          <tbody>
            {prov.map((p) => (
              <tr key={p.referencia}><td>{p.nombre}</td><td>{p.tipo_doc} {p.documento}</td><td>{p.referencia}</td><td>{p.concepto}</td></tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
