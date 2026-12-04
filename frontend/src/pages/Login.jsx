import { useState } from "react";
import { useAuth } from "../auth.jsx";
import { ErrorMsg } from "../components.jsx";

const DEMO = [
  ["Contador", "contador@concilia.test", "contador123"],
  ["Administrador", "admin@concilia.test", "admin123"],
  ["Revisor", "revisor@concilia.test", "revisor123"],
  ["Residente (Apto 204)", "residente@concilia.test", "residente123"],
];

export default function Login() {
  const { login } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [enviando, setEnviando] = useState(false);

  const entrar = async (e) => {
    e.preventDefault();
    setError("");
    setEnviando(true);
    try {
      await login(email, password);
    } catch (err) {
      setError(err.message);
    } finally {
      setEnviando(false);
    }
  };

  const usar = (correo, clave) => {
    setEmail(correo);
    setPassword(clave);
  };

  return (
    <div className="login-wrap">
      <form className="login-card" onSubmit={entrar}>
        <h1>CONCILIA PH</h1>
        <p className="sub">Ingreso al sistema</p>
        <ErrorMsg error={error} />
        <label htmlFor="email">Correo electrónico</label>
        <input id="email" type="email" value={email} autoComplete="username"
          onChange={(e) => setEmail(e.target.value)} required />
        <label htmlFor="password">Contraseña</label>
        <input id="password" type="password" value={password} autoComplete="current-password"
          onChange={(e) => setPassword(e.target.value)} required />
        <button className="btn" type="submit" disabled={enviando}>
          {enviando ? "Verificando…" : "Ingresar"}
        </button>

        <div className="demo">
          <b>Usuarios de demostración</b> (clic para rellenar):
          <div>
            {DEMO.map(([label, correo, clave]) => (
              <button type="button" key={correo} onClick={() => usar(correo, clave)}>
                {label}
              </button>
            ))}
          </div>
        </div>
      </form>
    </div>
  );
}
