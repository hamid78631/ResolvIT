"""Tables de ResolvIT."""
from datetime import datetime, timezone
from enum import StrEnum

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db.database import Base


def maintenant() -> datetime:
    return datetime.now(timezone.utc)


class Role(StrEnum):
    UTILISATEUR = "utilisateur"
    TECHNICIEN = "technicien"
    ADMIN = "administrateur"


class Statut(StrEnum):
    OUVERT = "ouvert"
    EN_COURS = "en cours"
    RESOLU = "résolu"
    CLOTURE = "clôturé"
    ROUVERT = "rouvert"


class Priorite(StrEnum):
    BASSE = "basse"
    MOYENNE = "moyenne"
    HAUTE = "haute"
    CRITIQUE = "critique"


class Site(Base):
    __tablename__ = "sites"
    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(unique=True)


class Service(Base):
    """Service informatique : Wi-Fi, VPN, messagerie..."""
    __tablename__ = "services"
    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(unique=True)
    etat: Mapped[str] = mapped_column(default="opérationnel")


class Utilisateur(Base):
    __tablename__ = "utilisateurs"
    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str]
    email: Mapped[str] = mapped_column(unique=True)
    mot_de_passe_hache: Mapped[str]
    role: Mapped[Role] = mapped_column(default=Role.UTILISATEUR)
    site_id: Mapped[int | None] = mapped_column(ForeignKey("sites.id"))


class Equipement(Base):
    __tablename__ = "equipements"
    id: Mapped[int] = mapped_column(primary_key=True)
    reference: Mapped[str] = mapped_column(unique=True)
    type: Mapped[str]
    proprietaire_id: Mapped[int | None] = mapped_column(ForeignKey("utilisateurs.id"))
    logiciels: Mapped[list["Logiciel"]] = relationship()


class Logiciel(Base):
    __tablename__ = "logiciels"
    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str]
    version: Mapped[str]
    equipement_id: Mapped[int] = mapped_column(ForeignKey("equipements.id"))


class Incident(Base):
    """Panne déclarée, qui touche un service sur un site."""
    __tablename__ = "incidents"
    id: Mapped[int] = mapped_column(primary_key=True)
    titre: Mapped[str]
    service_id: Mapped[int] = mapped_column(ForeignKey("services.id"))
    site_id: Mapped[int | None] = mapped_column(ForeignKey("sites.id"))
    debut: Mapped[datetime] = mapped_column(default=maintenant)
    fin: Mapped[datetime | None]


class Ticket(Base):
    __tablename__ = "tickets"
    id: Mapped[int] = mapped_column(primary_key=True)
    titre: Mapped[str]
    description: Mapped[str]
    categorie: Mapped[str]
    statut: Mapped[Statut] = mapped_column(default=Statut.OUVERT)
    priorite: Mapped[Priorite]
    demandeur_id: Mapped[int] = mapped_column(ForeignKey("utilisateurs.id"))
    technicien_id: Mapped[int | None] = mapped_column(ForeignKey("utilisateurs.id"))
    equipement_id: Mapped[int | None] = mapped_column(ForeignKey("equipements.id"))
    service_id: Mapped[int | None] = mapped_column(ForeignKey("services.id"))
    cree_le: Mapped[datetime] = mapped_column(default=maintenant)
    echeance: Mapped[datetime]
    interventions: Mapped[list["Intervention"]] = relationship(order_by="Intervention.date")


class Intervention(Base):
    __tablename__ = "interventions"
    id: Mapped[int] = mapped_column(primary_key=True)
    ticket_id: Mapped[int] = mapped_column(ForeignKey("tickets.id"))
    auteur_id: Mapped[int] = mapped_column(ForeignKey("utilisateurs.id"))
    note: Mapped[str]
    date: Mapped[datetime] = mapped_column(default=maintenant)
