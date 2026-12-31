import { FormEvent } from "react";
import { api, useDonnees, Session, Equipement, Personne } from "./api";

export default function Parc({ session }: { session: Session }) {
  const { data, erreur, agir } = useDonnees<Equipement[]>("/equipements", []);
  const admin = session.role === "administrateur";
  async function ajouter(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = e.currentTarget;
    if (await agir(() => api("/equipements", "POST", Object.fromEntries(new FormData(form))))) form.reset();
  }
  return (
    <>
      <h2>Parc</h2>
      <p className="erreur">{erreur}</p>
      {admin && (
        <form className="ligne" onSubmit={ajouter}>
          <input name="reference" placeholder="Référence" required />
          <input name="type" placeholder="Type" required />
          <button>Ajouter</button>
        </form>
      )}
      {admin ? <Liste data={data} affecter={(id, p) => agir(() => api(`/equipements/${id}`, "PATCH", { proprietaire_id: p }))} />
        : <Liste data={data} />}
    </>
  );
}

function Liste({ data, affecter }: { data: Equipement[]; affecter?: (id: number, p: number | null) => void }) {
  return (
    <table>
      <thead><tr><th>Référence</th><th>Type</th><th>Logiciels</th>{affecter && <th>Attribué à</th>}</tr></thead>
      <tbody>{data.map((q) => (
        <tr key={q.id}>
          <td>{q.reference}</td><td>{q.type}</td>
          <td>{q.logiciels.map((l) => `${l.nom} ${l.version}`).join(", ")}</td>
          {affecter && <td><Proprietaire valeur={q.proprietaire_id} choisir={(p) => affecter(q.id, p)} /></td>}
        </tr>
      ))}</tbody>
    </table>
  );
}

function Proprietaire({ valeur, choisir }: { valeur: number | null; choisir: (p: number | null) => void }) {
  const personnes = useDonnees<Personne[]>("/utilisateurs", []).data;
  return (
    <select value={valeur ?? ""} onChange={(e) => choisir(e.target.value ? Number(e.target.value) : null)}>
      <option value="">Personne</option>
      {personnes.map((p) => <option key={p.id} value={p.id}>{p.nom}</option>)}
    </select>
  );
}
