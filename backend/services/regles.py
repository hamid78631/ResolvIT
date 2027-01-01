"""Règles de gestion, sans accès à la base."""
from datetime import datetime, timedelta

from backend.db.models import Priorite, Role, Statut, Ticket, Utilisateur
from backend.services.erreurs import AccesRefuse, RegleViolee

# HYPOTHÈSE : matrice et délais à comparer avec ceux du sujet.
NIVEAUX = ("faible", "moyen", "élevé")
B, M, H, C = Priorite
MATRICE = {  # impact -> priorité selon l'urgence (faible, moyen, élevé)
    "faible": (B, B, M),
    "moyen": (B, M, H),
    "élevé": (M, H, C),
}
DELAIS = {C: timedelta(hours=4), H: timedelta(hours=8), M: timedelta(days=2), B: timedelta(days=5)}

TRANSITIONS = {
    Statut.OUVERT: {Statut.EN_COURS},
    Statut.EN_COURS: {Statut.RESOLU},
    Statut.RESOLU: {Statut.CLOTURE, Statut.ROUVERT},
    Statut.CLOTURE: {Statut.ROUVERT},
    Statut.ROUVERT: {Statut.EN_COURS},
}


def evaluer_priorite(impact: str, urgence: str) -> Priorite:
    if impact not in NIVEAUX or urgence not in NIVEAUX:
        raise RegleViolee(f"Impact et urgence doivent être parmi : {', '.join(NIVEAUX)}.")
    return MATRICE[impact][NIVEAUX.index(urgence)]


def calculer_echeance(priorite: Priorite, debut: datetime) -> datetime:
    return debut + DELAIS[priorite]


def verifier_transition(actuel: Statut, nouveau: Statut) -> None:
    if nouveau not in TRANSITIONS[actuel]:
        raise RegleViolee(f"Impossible de passer de « {actuel} » à « {nouveau} ».")


def verifier_acces(utilisateur: Utilisateur, ticket: Ticket) -> None:
    """Un simple utilisateur ne voit que ses propres tickets."""
    if utilisateur.role == Role.UTILISATEUR and ticket.demandeur_id != utilisateur.id:
        raise AccesRefuse("Ce ticket ne vous appartient pas.")
