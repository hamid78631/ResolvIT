"""Données fictives. Lancer : uv run python -m backend.db.seed"""
from sqlalchemy import select

from backend.db.database import SessionLocal, creer_tables
from backend.db.models import Equipement, Logiciel, Role, Service, Site, Statut, Utilisateur
from backend.services.comptes import hacher
from backend.services.tickets import enregistrer_ticket

MDP = "demo1234"  # mot de passe fictif, uniquement pour la démonstration


def remplir(db):
    if db.scalar(select(Utilisateur)):
        return
    sites = [Site(nom=n) for n in ("Casablanca", "Rabat")]
    services = [Service(nom=n) for n in ("Wi-Fi", "VPN", "Messagerie", "Impression",
                                         "Authentification", "Intranet", "Fichiers", "Téléphonie")]
    db.add_all(sites + services)
    db.flush()
    empreinte = hacher(MDP)

    def compte(email, role, i):
        return Utilisateur(nom=email.title(), email=f"{email}@demo.ma", role=role,
                           mot_de_passe_hache=empreinte, site_id=sites[i % 2].id)

    users = [compte(f"user{i}", Role.UTILISATEUR, i) for i in range(1, 13)]
    techs = [compte(f"tech{i}", Role.TECHNICIEN, i) for i in range(1, 4)]
    db.add_all(users + techs + [compte("admin", Role.ADMIN, 0)])
    db.flush()
    equipements = [Equipement(reference=f"EQ-{i:03}", type=("PC portable", "Imprimante", "Téléphone")[i % 3],
                              proprietaire_id=users[i % 12].id,
                              logiciels=[Logiciel(nom="Client VPN", version="5.1")] if i % 3 == 0 else [])
                   for i in range(30)]
    db.add_all(equipements)
    db.flush()
    niveaux = ("faible", "moyen", "élevé")
    for i in range(25):
        service = services[i % 8]
        t = enregistrer_ticket(db, users[i % 12], f"Problème {service.nom}", "Ticket de démonstration",
                               service.nom, niveaux[i % 3], niveaux[(i // 3) % 3],
                               equipement_id=equipements[i].id, service_id=service.id)
        t.technicien_id = techs[i % 3].id
        t.statut = list(Statut)[i % 5]
    db.commit()


if __name__ == "__main__":
    creer_tables()
    with SessionLocal() as db:
        remplir(db)
    print("Base prête.")
