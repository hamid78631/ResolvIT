import pytest
from sqlalchemy import create_engine

from backend.db.database import creer_tables
from backend.db.models import Priorite, Role, Statut, Ticket, Utilisateur
from backend.services import regles
from backend.services.erreurs import AccesRefuse, RegleViolee


def test_priorite():
    assert regles.evaluer_priorite("élevé", "élevé") == Priorite.CRITIQUE
    assert regles.evaluer_priorite("faible", "moyen") == Priorite.BASSE


def test_impact_invalide():
    with pytest.raises(RegleViolee):
        regles.evaluer_priorite("énorme", "faible")


def test_transitions():
    regles.verifier_transition(Statut.OUVERT, Statut.EN_COURS)
    with pytest.raises(RegleViolee):
        regles.verifier_transition(Statut.OUVERT, Statut.CLOTURE)


def test_ticket_d_un_autre():
    moi = Utilisateur(id=1, role=Role.UTILISATEUR)
    with pytest.raises(AccesRefuse):
        regles.verifier_acces(moi, Ticket(demandeur_id=2))


def test_creation_des_tables():
    creer_tables(create_engine("sqlite://"))
