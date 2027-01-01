import os
import secrets
from datetime import timedelta

import jwt
from dotenv import load_dotenv
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer

from backend.db.database import SessionLocal
from backend.db.models import Utilisateur, maintenant

load_dotenv()
# Sans SECRET_KEY dans .env, les sessions expirent à chaque redémarrage.
CLE = os.getenv("SECRET_KEY") or secrets.token_hex(32)
oauth2 = OAuth2PasswordBearer(tokenUrl="connexion")


def get_db():
    with SessionLocal() as db:
        yield db


def creer_jeton(u: Utilisateur) -> str:
    return jwt.encode({"sub": str(u.id), "exp": maintenant() + timedelta(hours=8)}, CLE, algorithm="HS256")


def utilisateur_courant(jeton: str = Depends(oauth2), db=Depends(get_db)) -> Utilisateur:
    """À réutiliser par les parties B et C pour connaître l'utilisateur et son rôle."""
    try:
        u = db.get(Utilisateur, int(jwt.decode(jeton, CLE, algorithms=["HS256"])["sub"]))
    except jwt.InvalidTokenError:
        u = None
    if u is None:
        raise HTTPException(401, "Session invalide, reconnectez-vous.")
    return u
