import { useState, FormEvent } from "react";
import { createRoot } from "react-dom/client";
import { api, lireSession, Session } from "./api";
import Tickets from "./Tickets";
import Parc from "./Parc";
import "./style.css";

function Connexion({ entrer }: { entrer: (s: Session) => void }) {
  const [erreur, setErreur] = useState("");
  async function envoyer(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const champs = new URLSearchParams(new FormData(e.currentTarget) as never);
    try {
      const s = await api<Session>("/connexion", "POST", champs);
      sessionStorage.setItem("session", JSON.stringify(s));
      entrer(s);
    } catch (err) { setErreur((err as Error).message); }
  }
  return (
    <form onSubmit={envoyer}>
      <h1>ResolvIT</h1>
      <div className="ligne">
        <input name="username" type="email" placeholder="E-mail" required />
        <input name="password" type="password" placeholder="Mot de passe" required />
        <button>Se connecter</button>
      </div>
      <p className="erreur">{erreur}</p>
    </form>
  );
}

function App() {
  const [session, setSession] = useState(lireSession);
  const [page, setPage] = useState("tickets");
  if (!session) return <Connexion entrer={setSession} />;
  return (
    <>
      <nav>
        <button onClick={() => setPage("tickets")}>Tickets</button>
        <button onClick={() => setPage("parc")}>Parc</button>
        {session.role === "technicien" && <button onClick={() => setPage("file")}>Ma file</button>}
        <span>{session.nom} ({session.role})</span>
        <button onClick={() => { sessionStorage.clear(); setSession(null); }}>Déconnexion</button>
      </nav>
      {page === "parc" ? <Parc session={session} /> : <Tickets key={page} session={session} file={page === "file"} />}
    </>
  );
}

createRoot(document.getElementById("root")!).render(<App />);
