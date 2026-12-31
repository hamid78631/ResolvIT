import { useCallback, useEffect, useState } from "react";

export type Session = { access_token: string; role: string; nom: string; id: number };
export type Intervention = { id: number; note: string; date: string; auteur_id: number };
export type Ticket = {
  id: number; titre: string; description: string; categorie: string; statut: string;
  priorite: string; echeance: string; technicien_id: number | null; interventions?: Intervention[];
};
export type Equipement = { id: number; reference: string; type: string; proprietaire_id: number | null;
  logiciels: { nom: string; version: string }[] };
export type Personne = { id: number; nom: string; role: string };

export const STATUTS = ["ouvert", "en cours", "résolu", "clôturé", "rouvert"];
export const PRIORITES = ["basse", "moyenne", "haute", "critique"];
export const NIVEAUX = ["faible", "moyen", "élevé"];
const URL_API = "http://127.0.0.1:8000";

export const lireSession = (): Session | null => JSON.parse(sessionStorage.getItem("session") ?? "null");

export async function api<T>(chemin: string, method = "GET", corps?: unknown): Promise<T> {
  const form = corps instanceof URLSearchParams;
  const headers: Record<string, string> = {};
  const s = lireSession();
  if (s) headers.Authorization = `Bearer ${s.access_token}`;
  if (corps && !form) headers["Content-Type"] = "application/json";
  const r = await fetch(URL_API + chemin, { method, headers, body: form ? corps : corps ? JSON.stringify(corps) : undefined });
  const data = await r.json().catch(() => ({}));
  if (r.status === 401 && s) { sessionStorage.clear(); location.reload(); }
  if (!r.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Vérifiez les champs saisis.");
  return data as T;
}

export function useDonnees<T>(chemin: string, vide: T) {
  const [data, setData] = useState<T>(vide);
  const [erreur, setErreur] = useState("");
  const recharger = useCallback(() => {
    api<T>(chemin).then((d) => { setData(d); setErreur(""); }).catch((e) => setErreur(e.message));
  }, [chemin]);
  useEffect(recharger, [recharger]);
  const agir = async (action: () => Promise<unknown>) => {
    try { await action(); setErreur(""); recharger(); return true; }
    catch (e) { setErreur((e as Error).message); return false; }
  };
  return { data, erreur, agir };
}
