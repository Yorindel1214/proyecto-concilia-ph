// Componentes de interfaz reutilizables (sistema de diseño de DOC-05).

export function Tag({ estado }) {
  const map = {
    ok: ["t-ok", "Identificado"],
    warn: ["t-warn", "Compartida"],
    bad: ["t-bad", "Bandeja"],
    bank: ["t-bank", "Banco"],
  };
  const [cls, txt] = map[estado] || ["t-bank", estado];
  return <span className={`tag ${cls}`}>{txt}</span>;
}

export function Kpi({ n, l, tono = "", children }) {
  return (
    <div className={`kpi ${tono}`}>
      <div className="n">{n}</div>
      <div className="l">
        {l}
        {children}
      </div>
    </div>
  );
}

export function Cargando({ texto = "Cargando…" }) {
  return <p className="mut">{texto}</p>;
}

export function ErrorMsg({ error }) {
  if (!error) return null;
  return <div className="err">{error}</div>;
}
