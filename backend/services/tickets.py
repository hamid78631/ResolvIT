"""Fonctions partagées par l'API et le serveur MCP. `user` vient toujours de la session."""
from collections import Counter

from sqlalchemy import select

from backend.db.models import (Equipement, Incident, Intervention, Priorite, Role, Service, Site,
                               Statut, Ticket, Utilisateur, maintenant)
from backend.services import regles
from backend.services.erreurs import AccesRefuse, Introuvable, RegleViolee


def _exiger(db, modele, id):
    objet = db.get(modele, id)
    if objet is None:
        raise Introuvable(f"{modele.__name__} {id} introuvable.")
    return objet


def _personnel(user):
    if user.role == Role.UTILISATEUR:
        raise AccesRefuse("Action réservée au support.")


def consulter_ticket(db, user, ticket_id: int) -> Ticket:
    t = _exiger(db, Ticket, ticket_id)
    regles.verifier_acces(user, t)
    return t


def consulter_tickets(db, user, statut=None, priorite=None, categorie=None) -> list[Ticket]:
    q = select(Ticket)
    if user.role == Role.UTILISATEUR:
        q = q.where(Ticket.demandeur_id == user.id)
    for colonne, valeur in ((Ticket.statut, statut), (Ticket.priorite, priorite), (Ticket.categorie, categorie)):
        if valeur:
            q = q.where(colonne == valeur)
    ordre = list(Priorite)
    return sorted(db.scalars(q), key=lambda t: (-ordre.index(t.priorite), t.echeance))


def enregistrer_ticket(db, user, titre, description, categorie, impact, urgence,
                       equipement_id=None, service_id=None) -> Ticket:
    if equipement_id is None and service_id is None:
        raise RegleViolee("Indiquez un équipement ou un service.")
    if equipement_id is not None:
        eq = _exiger(db, Equipement, equipement_id)
        if user.role == Role.UTILISATEUR and eq.proprietaire_id != user.id:
            raise AccesRefuse("Cet équipement ne vous est pas attribué.")
    if service_id is not None:
        _exiger(db, Service, service_id)
    priorite = regles.evaluer_priorite(impact, urgence)
    debut = maintenant()
    t = Ticket(titre=titre, description=description, categorie=categorie, priorite=priorite,
               demandeur_id=user.id, equipement_id=equipement_id, service_id=service_id,
               cree_le=debut, echeance=regles.calculer_echeance(priorite, debut))
    db.add(t)
    db.commit()
    return t


def _traitant(user, t):
    _personnel(user)
    if user.role == Role.TECHNICIEN and t.technicien_id != user.id:
        raise AccesRefuse("Ce ticket ne vous est pas affecté.")


def changer_statut(db, user, ticket_id, nouveau: Statut) -> Ticket:
    t = consulter_ticket(db, user, ticket_id)
    if not (user.role == Role.UTILISATEUR and nouveau in (Statut.CLOTURE, Statut.ROUVERT)):
        _traitant(user, t)
    regles.verifier_transition(t.statut, nouveau)
    t.statut = nouveau
    db.commit()
    return t


def ajouter_intervention(db, user, ticket_id, note: str) -> Ticket:
    t = consulter_ticket(db, user, ticket_id)
    if user.role != Role.UTILISATEUR:
        _traitant(user, t)
    if t.statut == Statut.CLOTURE:
        raise RegleViolee("Ticket clôturé : rouvrez-le d'abord.")
    t.interventions.append(Intervention(auteur_id=user.id, note=note))
    db.commit()
    return t


def modifier_ticket(db, user, ticket_id, technicien_id=None, priorite=None) -> Ticket:
    _personnel(user)
    t = consulter_ticket(db, user, ticket_id)
    if t.statut == Statut.CLOTURE:
        raise RegleViolee("Ticket déjà clôturé.")
    if technicien_id is not None:
        if _exiger(db, Utilisateur, technicien_id).role != Role.TECHNICIEN:
            raise RegleViolee("Le compte choisi n'est pas un technicien.")
        t.technicien_id = technicien_id
    if priorite is not None:
        t.priorite = priorite
        t.echeance = regles.calculer_echeance(priorite, t.cree_le)
    db.commit()
    return t


def rechercher_incidents(db, service_id=None, site_id=None, depuis=None, en_cours=True) -> list[Incident]:
    q = select(Incident)
    if service_id:
        q = q.where(Incident.service_id == service_id)
    if site_id:
        q = q.where(Incident.site_id == site_id)
    if depuis:
        q = q.where(Incident.debut >= depuis)
    if en_cours:
        q = q.where(Incident.fin.is_(None))
    return list(db.scalars(q))


def declarer_incident(db, user, titre, service_id, site_id=None) -> Incident:
    _personnel(user)
    _exiger(db, Service, service_id)
    if site_id is not None:
        _exiger(db, Site, site_id)
    if any(i.site_id == site_id for i in rechercher_incidents(db, service_id=service_id)):
        raise RegleViolee("Un incident est déjà ouvert pour ce service sur ce site.")
    i = Incident(titre=titre, service_id=service_id, site_id=site_id)
    db.add(i)
    db.commit()
    return i


def lister_equipements(db, user) -> list[Equipement]:
    q = select(Equipement)
    if user.role == Role.UTILISATEUR:
        q = q.where(Equipement.proprietaire_id == user.id)
    return list(db.scalars(q))


def ajouter_equipement(db, user, reference, type, proprietaire_id=None) -> Equipement:
    if user.role != Role.ADMIN:
        raise AccesRefuse("Action réservée à l'administrateur.")
    if db.scalar(select(Equipement).where(Equipement.reference == reference)):
        raise RegleViolee("Cette référence existe déjà.")
    if proprietaire_id is not None:
        _exiger(db, Utilisateur, proprietaire_id)
    e = Equipement(reference=reference, type=type, proprietaire_id=proprietaire_id)
    db.add(e)
    db.commit()
    return e


def statistiques(db, user) -> dict:
    tickets = consulter_tickets(db, user)
    return {f"par_{c}": Counter(getattr(t, c) for t in tickets) for c in ("categorie", "priorite", "statut")}


def affecter_equipement(db, user, equipement_id: int, proprietaire_id: int | None) -> Equipement:
    if user.role != Role.ADMIN:
        raise AccesRefuse("Action réservée à l'administrateur.")
    e = _exiger(db, Equipement, equipement_id)
    if proprietaire_id is not None:
        _exiger(db, Utilisateur, proprietaire_id)
    e.proprietaire_id = proprietaire_id
    db.commit()
    return e


def lister_utilisateurs(db, user) -> list[Utilisateur]:
    _personnel(user)
    return list(db.scalars(select(Utilisateur)))
