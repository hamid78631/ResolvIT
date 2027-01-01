"""Erreurs métier : l'API et le serveur MCP les traduisent en messages."""


class ErreurMetier(Exception):
    pass


class Introuvable(ErreurMetier):
    pass


class AccesRefuse(ErreurMetier):
    pass


class RegleViolee(ErreurMetier):
    pass
