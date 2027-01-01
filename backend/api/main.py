from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, Field

from backend.api.securite import creer_jeton, get_db, utilisateur_courant
from backend.db.database import creer_tables
from backend.db.models import Priorite, Service, Statut
from backend.services import comptes, tickets
from backend.services.erreurs import AccesRefuse, ErreurMetier, Introuvable


@asynccontextmanager
async def demarrage(app):
    creer_tables()
    yield


app = FastAPI(title="ResolvIT", lifespan=demarrage)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"],
                   allow_methods=["*"], allow_headers=["*"])


@app.exception_handler(ErreurMetier)
def erreur_metier(request: Request, e: ErreurMetier):
    code = 404 if isinstance(e, Introuvable) else 403 if isinstance(e, AccesRefuse) else 400
    return JSONResponse({"detail": str(e)}, status_code=code)


def en_dict(o):
    return {c.name: getattr(o, c.name) for c in o.__table__.columns}


def fiche(t):
    return en_dict(t) | {"interventions": [en_dict(i) for i in t.interventions]}


class NouveauTicket(BaseModel):
    titre: str = Field(min_length=3)
    description: str = Field(min_length=3)
    categorie: str
    impact: str
    urgence: str
    equipement_id: int | None = None
    service_id: int | None = None


class NouveauStatut(BaseModel):
    statut: Statut


class Note(BaseModel):
    note: str = Field(min_length=1)


class Modification(BaseModel):
    technicien_id: int | None = None
    priorite: Priorite | None = None


class NouvelIncident(BaseModel):
    titre: str
    service_id: int
    site_id: int | None = None


class NouvelEquipement(BaseModel):
    reference: str
    type: str
    proprietaire_id: int | None = None


User = Depends(utilisateur_courant)
Db = Depends(get_db)


@app.post("/connexion")
def connexion(form: OAuth2PasswordRequestForm = Depends(), db=Db):
    u = comptes.authentifier(db, form.username, form.password)
    if not u:
        raise HTTPException(401, "E-mail ou mot de passe incorrect.")
    return {"access_token": creer_jeton(u), "token_type": "bearer", "role": u.role, "nom": u.nom, "id": u.id}


@app.get("/tickets")
def liste(statut: Statut | None = None, priorite: Priorite | None = None,
          categorie: str | None = None, user=User, db=Db):
    return [en_dict(t) for t in tickets.consulter_tickets(db, user, statut, priorite, categorie)]


@app.post("/tickets", status_code=201)
def creer(d: NouveauTicket, user=User, db=Db):
    return fiche(tickets.enregistrer_ticket(db, user, **d.model_dump()))


@app.get("/tickets/{id}")
def detail(id: int, user=User, db=Db):
    return fiche(tickets.consulter_ticket(db, user, id))


@app.patch("/tickets/{id}/statut")
def statut(id: int, d: NouveauStatut, user=User, db=Db):
    return fiche(tickets.changer_statut(db, user, id, d.statut))


@app.post("/tickets/{id}/interventions", status_code=201)
def intervention(id: int, d: Note, user=User, db=Db):
    return fiche(tickets.ajouter_intervention(db, user, id, d.note))


@app.patch("/tickets/{id}")
def modifier(id: int, d: Modification, user=User, db=Db):
    return fiche(tickets.modifier_ticket(db, user, id, **d.model_dump()))


@app.get("/incidents")
def incidents(service_id: int | None = None, site_id: int | None = None,
              depuis: datetime | None = None, en_cours: bool = True, user=User, db=Db):
    return [en_dict(i) for i in tickets.rechercher_incidents(db, service_id, site_id, depuis, en_cours)]


@app.post("/incidents", status_code=201)
def declarer(d: NouvelIncident, user=User, db=Db):
    return en_dict(tickets.declarer_incident(db, user, **d.model_dump()))


@app.get("/equipements")
def parc(user=User, db=Db):
    return [en_dict(e) | {"logiciels": [en_dict(l) for l in e.logiciels]}
            for e in tickets.lister_equipements(db, user)]


@app.post("/equipements", status_code=201)
def nouvel_equipement(d: NouvelEquipement, user=User, db=Db):
    return en_dict(tickets.ajouter_equipement(db, user, **d.model_dump()))


@app.get("/services")
def services(user=User, db=Db):
    return [en_dict(s) for s in db.query(Service)]


@app.get("/statistiques")
def stats(user=User, db=Db):
    return tickets.statistiques(db, user)


class Affectation(BaseModel):
    proprietaire_id: int | None = None


@app.patch("/equipements/{id}")
def affecter(id: int, d: Affectation, user=User, db=Db):
    return en_dict(tickets.affecter_equipement(db, user, id, d.proprietaire_id))


@app.get("/utilisateurs")
def utilisateurs(user=User, db=Db):
    return [{"id": u.id, "nom": u.nom, "role": u.role} for u in tickets.lister_utilisateurs(db, user)]
