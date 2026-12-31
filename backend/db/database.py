"""Connexion à la base SQLite."""
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


class Base(DeclarativeBase):
    pass


engine = create_engine("sqlite:///resolvit.db")
SessionLocal = sessionmaker(bind=engine)


def creer_tables(moteur=engine) -> None:
    from backend.db import models  # noqa: F401 (enregistre les tables)

    Base.metadata.create_all(moteur)
