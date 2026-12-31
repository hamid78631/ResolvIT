from typing import Literal 
from donnees import ELEMENTS 

from mcp.server import MCPServer

mcp = MCPServer("ResolvIT")


@mcp.tool()
def rechercher_actifs_incidents(
    objet: Literal["equipement", "service", "incident"],
    site: str | None = None,
    etat: str | None = None,
) -> list[dict]:
    """Recherche des équipements, des services ou des incidents.

    objet : ce que l'on cherche.
    site : ville du site, par exemple Casablanca. Optionnel.
    etat : actif, en panne, en cours ou résolu. Optionnel.
    """
    resultats = []
    for element in ELEMENTS:
        if element["objet"] != objet:
            continue
        if site and element["site"].lower() != site.lower():
            continue
        if etat and element["etat"].lower() != etat.lower():
            continue
        resultats.append(element)
    return resultats

if __name__ == "__main__":
    mcp.run()