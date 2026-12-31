import { FormEvent, useState } from "react";
import { api, useDonnees, Session, Ticket, Equipement, Personne, STATUTS, PRIORITES, NIVEAUX } from "./api";

const Options = ({ valeurs }: { valeurs: string[] }) => <>{valeurs.map((v) => <option key={v}>{v}</option>)}</>;

export default function Tickets({ session, file }: { session: Session; file: boolean }) {
  const [filtres, setFiltres] = useState({ statut: "", priorite: "", categorie: "" });
  const [choisi, setChoisi] = useState<number | null>(null);
  const requete = new URLSearchParams(Object.entries(filtres).filter(([, v]) => v));
  const { data, erreur, agir } = useDonnees<Ticket[]>(`/tickets?${requete}`, []);
  // L'API trie déjà par priorité puis par échéance.
  const liste = file
    ? data.filter((t) => t.technicien_id === session.id && !["résolu", "clôturé"].includes(t.statut))
    : data;

  if (choisi) return <Fiche id={choisi} session={session} retour={() => { setChoisi(null); agir(async () => {}); }} />;
  return (
    <>
      <h2>{file ? "Ma file" : "Tickets"}</h2>
      <div className="ligne">
        <select value={filtres.statut} onChange={(e) => setFiltres({ ...filtres, statut: e.target.value })}>
          <option value="">Tous les statuts</option><Options valeurs={STATUTS} />
        </select>
        <select value={filtres.priorite} onChange={(e) => setFiltres({ ...filtres, priorite: e.target.value })}>
          <option value="">Toutes les priorités</option><Options valeurs={PRIORITES} />
        </select>
        <input value={filtres.categorie} placeholder="Catégorie exacte" onChange={(e) => setFiltres({ ...filtres, categorie: e.target.value })} />
      </div>
      <p className="erreur">{erreur}</p>
      <table>
        <thead><tr><th>N°</th><th>Titre</th><th>Statut</th><th>Priorité</th><th>Échéance (UTC)</th></tr></thead>
        <tbody>{liste.map((t) => (
          <tr key={t.id}>
            <td>{t.id}</td><td><button onClick={() => setChoisi(t.id)}>{t.titre}</button></td>
            <td><span className="badge">{t.statut}</span></td><td><span className="badge" data-v={t.priorite}>{t.priorite}</span></td><td>{t.echeance.slice(0, 16).replace("T", " ")}</td>
          </tr>
        ))}</tbody>
      </table>
      {!file && <Creation creer={(corps) => agir(() => api("/tickets", "POST", corps))} />}
    </>
  );
}

function Creation({ creer }: { creer: (c: unknown) => Promise<boolean> }) {
  const equipements = useDonnees<Equipement[]>("/equipements", []).data;
  async function envoyer(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = e.currentTarget;
    const c = Object.fromEntries(new FormData(form));
    if (confirm("Créer ce ticket ?") && await creer({ ...c, equipement_id: Number(c.equipement_id) })) form.reset();
  }
  return (
    <form onSubmit={envoyer}>
      <h3>Nouveau ticket</h3>
      <div className="ligne">
        <input name="titre" placeholder="Titre" minLength={3} required />
        <input name="description" placeholder="Description" minLength={3} required />
        <input name="categorie" placeholder="Catégorie" required />
        <label>Impact <select name="impact"><Options valeurs={NIVEAUX} /></select></label>
        <label>Urgence <select name="urgence"><Options valeurs={NIVEAUX} /></select></label>
        <select name="equipement_id" required>
          <option value="">Équipement</option>
          {equipements.map((q) => <option key={q.id} value={q.id}>{q.reference} ({q.type})</option>)}
        </select>
        <button>Créer</button>
      </div>
    </form>
  );
}

function Fiche({ id, session, retour }: { id: number; session: Session; retour: () => void }) {
  const { data: t, erreur, agir } = useDonnees<Ticket | null>(`/tickets/${id}`, null);
  const [note, setNote] = useState("");
  const support = session.role !== "utilisateur";
  if (!t) return <><button onClick={retour}>Retour</button><p className="erreur">{erreur}</p></>;
  const modifier = (chemin: string, corps: unknown) =>
    confirm("Confirmer la modification ?") && agir(() => api(`/tickets/${id}${chemin}`, "PATCH", corps));
  return (
    <>
      <button onClick={retour}>Retour</button>
      <h2>#{t.id} {t.titre}</h2>
      <p>{t.description}</p>
      <p>{t.categorie} · {t.statut} · priorité {t.priorite}</p>
      <p className="erreur">{erreur}</p>
      <div className="ligne">
        <select value="" onChange={(e) => modifier("/statut", { statut: e.target.value })}>
          <option value="">Changer le statut</option>
          <Options valeurs={support ? STATUTS : ["clôturé", "rouvert"]} />
        </select>
        {support && <>
          <select value={t.priorite} onChange={(e) => modifier("", { priorite: e.target.value })}>
            <Options valeurs={PRIORITES} />
          </select>
          <Techniciens valeur={t.technicien_id} choisir={(v) => modifier("", { technicien_id: v })} />
        </>}
      </div>
      <h3>Interventions</h3>
      <ul>{t.interventions?.map((i) => <li key={i.id}>{i.date.slice(0, 10)} : {i.note}</li>)}</ul>
      <div className="ligne">
        <textarea value={note} onChange={(e) => setNote(e.target.value)} placeholder="Ajouter une note" />
        <button disabled={!note.trim()} onClick={async () => {
          if (await agir(() => api(`/tickets/${id}/interventions`, "POST", { note }))) setNote("");
        }}>Ajouter</button>
      </div>
    </>
  );
}

function Techniciens({ valeur, choisir }: { valeur: number | null; choisir: (id: number) => void }) {
  const personnes = useDonnees<Personne[]>("/utilisateurs", []).data;
  return (
    <select value={valeur ?? ""} onChange={(e) => choisir(Number(e.target.value))}>
      <option value="" disabled>Non affecté</option>
      {personnes.filter((p) => p.role === "technicien").map((p) => <option key={p.id} value={p.id}>{p.nom}</option>)}
    </select>
  );
}
