import hashlib, hmac, os

from sqlalchemy import select

from backend.db.models import Utilisateur


def hacher(mdp: str, sel: bytes | None = None) -> str:
    sel = sel or os.urandom(16)
    return sel.hex() + ":" + hashlib.pbkdf2_hmac("sha256", mdp.encode(), sel, 100_000).hex()


def authentifier(db, email: str, mdp: str) -> Utilisateur | None:
    u = db.scalar(select(Utilisateur).where(Utilisateur.email == email))
    if u and hmac.compare_digest(u.mot_de_passe_hache, hacher(mdp, bytes.fromhex(u.mot_de_passe_hache.split(":")[0]))):
        return u
    return None
