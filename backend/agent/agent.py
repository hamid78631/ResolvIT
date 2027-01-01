import asyncio
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.mcp import MCPAdapter

load_dotenv()

RACINE = Path(__file__).parents[2]
SERVEUR = RACINE / "mcp_server" / "server.py"

CONSIGNE = """Tu es ResolvIT, l'assistant du support informatique.
Réponds en français, avec des phrases courtes et simples.

Règles :
- Utilise tes outils pour parler des équipements, des services et des incidents.
- N'invente jamais une information. Si tu ne trouves rien, dis-le.
- S'il te manque une information, pose une question à l'utilisateur.
- Ne demande jamais de mot de passe.
"""


async def demander(question: str) -> list:
    """Pose une question à l'agent et renvoie toute la conversation."""
    modele = init_chat_model(os.environ["LLM_MODEL"], temperature=0)

    async with MCPAdapter(SERVEUR) as adaptateur:
        outils = await adaptateur.list_tools()
        agent = create_agent(modele, outils, system_prompt=CONSIGNE)
        resultat = await agent.ainvoke({"messages": [{"role": "user", "content": question}]})

    return resultat["messages"]


if __name__ == "__main__":
    question = input("Votre question : ")
    for message in asyncio.run(demander(question)):
        message.pretty_print()