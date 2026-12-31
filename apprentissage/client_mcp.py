import asyncio
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters

SERVEUR = Path(__file__).parent / "serveur_mcp.py"


async def main():
    parametres = StdioServerParameters(command=sys.executable, args=[str(SERVEUR)])

    async with Client(parametres) as client:
        # Découvrir les outils
        reponse = await client.list_tools()
        for outil in reponse.tools:
            print("Outil :", outil.name, "-", outil.description)

        # Appeler un outil
        resultat = await client.call_tool("consulter_ticket", {"numero": "INC-1042"})
        print("Résultat :", resultat.content[0].text)


asyncio.run(main())