import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.api.main import app
from backend.api.securite import get_db
from backend.db.database import creer_tables
from backend.db.seed import MDP, remplir


@pytest.fixture
def client():
    moteur = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    creer_tables(moteur)
    Session = sessionmaker(bind=moteur)
    with Session() as db:
        remplir(db)

    def base_de_test():
        with Session() as db:
            yield db

    app.dependency_overrides[get_db] = base_de_test
    yield TestClient(app)
    app.dependency_overrides.clear()


def entete(client, nom):
    r = client.post("/connexion", data={"username": f"{nom}@demo.ma", "password": MDP})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_connexion_refusee(client):
    assert client.post("/connexion", data={"username": "user1@demo.ma", "password": "x"}).status_code == 401
    assert client.get("/tickets").status_code == 401


def test_droits(client):
    u1 = entete(client, "user1")
    assert len(client.get("/tickets", headers=entete(client, "admin")).json()) == 25
    miens = client.get("/tickets", headers=u1).json()
    assert len({t["demandeur_id"] for t in miens}) == 1
    assert client.get("/tickets/2", headers=u1).status_code == 403
    assert client.get("/tickets/999", headers=u1).status_code == 404


def test_cycle_de_vie(client):
    u, a, tech = entete(client, "user1"), entete(client, "admin"), entete(client, "tech1")
    eq = client.get("/equipements", headers=u).json()[0]["id"]
    d = {"titre": "VPN bloqué", "description": "Erreur 809", "categorie": "VPN",
         "impact": "élevé", "urgence": "élevé", "equipement_id": eq}
    r = client.post("/tickets", json=d, headers=u)
    assert r.status_code == 201 and r.json()["priorite"] == "critique"
    url = f"/tickets/{r.json()['id']}"
    assert client.patch(url + "/statut", json={"statut": "en cours"}, headers=tech).status_code == 403
    tech_id = client.get("/tickets/1", headers=a).json()["technicien_id"]
    assert client.patch(url, json={"technicien_id": tech_id}, headers=a).status_code == 200
    for s in ("en cours", "résolu"):
        assert client.patch(url + "/statut", json={"statut": s}, headers=tech).status_code == 200
    assert client.patch(url + "/statut", json={"statut": "clôturé"}, headers=u).status_code == 200
    assert client.post(url + "/interventions", json={"note": "x"}, headers=u).status_code == 400
    assert client.post("/tickets", json=d | {"equipement_id": 2}, headers=u).status_code == 403
    assert client.post("/tickets", json=d | {"impact": "énorme"}, headers=u).status_code == 400


def test_incidents_et_stats(client):
    a = entete(client, "admin")
    d = {"titre": "Panne VPN", "service_id": 2}
    assert client.post("/incidents", json=d, headers=a).status_code == 201
    assert client.post("/incidents", json=d, headers=a).status_code == 400
    assert sum(client.get("/statistiques", headers=a).json()["par_statut"].values()) == 25


def test_parc(client):
    a, u = entete(client, "admin"), entete(client, "user1")
    assert client.patch("/equipements/1", json={"proprietaire_id": 2}, headers=u).status_code == 403
    assert client.patch("/equipements/1", json={"proprietaire_id": 2}, headers=a).json()["proprietaire_id"] == 2
    assert client.get("/utilisateurs", headers=u).status_code == 403
