import { useState } from "react";
import { useAuth } from "./auth.jsx";
import Login from "./pages/Login.jsx";
import Inicio from "./pages/Inicio.jsx";
import Conciliacion from "./pages/Conciliacion.jsx";
import Bandeja from "./pages/Bandeja.jsx";
import Cartera from "./pages/Cartera.jsx";
import DatosBase from "./pages/DatosBase.jsx";

const ROL_LABEL = {
  admin: "Administrador",
  contador: "Contador",
  revisor: "Revisor",
  residente: "Residente",
};

// Pestañas visibles por rol (RNF-001: el backend también valida el permiso).
const TABS = [
  { id: "inicio", label: "Inicio", roles: ["admin", "contador", "revisor", "residente"] },
  { id: "conciliacion", label: "Conciliación", roles: ["admin", "contador", "revisor"] },
  { id: "bandeja", label: "Bandeja de pendientes", roles: ["admin", "contador", "revisor"] },
  { id: "cartera", label: "Estado de cuenta", roles: ["admin", "contador", "revisor", "residente"] },
  { id: "datos", label: "Datos base", roles: ["admin", "contador", "revisor"] },
];

export default function App() {
  const { user, cargando, logout } = useAuth();
  const [vista, setVista] = useState(null);

  if (cargando) return <div className="login-wrap"><div className="login-card">Cargando…</div></div>;
  if (!user) return <Login />;

  const tabs = TABS.filter((t) => t.roles.includes(user.rol));
  const actual = vista && tabs.some((t) => t.id === vista)
    ? vista
    : user.rol === "residente" ? "cartera" : "inicio";

  return (
    <>
      <header className="app">
        <div>
          <div className="logo">CONCILIA PH</div>
          <div className="sub">Gestión administrativa y financiera para propiedad horizontal</div>
        </div>
        <div className="sp" />
        <div className="rolbox">
          <span>Copropiedad:</span>
          <strong>Edificio Torres del Poblado PH</strong>
        </div>
        <div className="rolbox">
          <span>{user.nombre}</span>
          <span className="chip">{ROL_LABEL[user.rol] || user.rol}</span>
        </div>
        <button className="btn sec" style={{ background: "transparent", color: "#fff", borderColor: "rgba(255,255,255,.6)" }} onClick={logout}>
          Salir
        </button>
      </header>

      <nav className="tabs">
        {tabs.map((t) => (
          <button key={t.id} className={actual === t.id ? "on" : ""} onClick={() => setVista(t.id)}>
            {t.label}
          </button>
        ))}
      </nav>

      <main>
        {actual === "inicio" && <Inicio />}
        {actual === "conciliacion" && <Conciliacion />}
        {actual === "bandeja" && <Bandeja />}
        {actual === "cartera" && <Cartera user={user} />}
        {actual === "datos" && <DatosBase />}
        <div className="footer">
          CONCILIA PH · datos ficticios (Edificio Torres del Poblado PH) · SENA – ADSO · Ficha 3314811
        </div>
      </main>
    </>
  );
}
