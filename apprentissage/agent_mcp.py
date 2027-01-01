import asyncio
from pathlib import Path 
import os 
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model 
from langchain.mcp import MCPAdapter

load_dotenv()

SERVEUR = Path(__file__).parent / "serveur_mcp.py"

async def main() : 
    model = init_chat_model(os.environ["LLM_MODEL"])

    async with MCPAdapter(SERVEUR) as adapter : 

        tools = await adapter.list_tools()

        agent = create_agent(
            model , 
            tools , 
            system_prompt="Tu es l'assistant du support informatique. Réponds en français, en deux phrases maximum.",
        )

        question = "Où en est mon ticket INC-1042 ?"
        resultat = await agent.ainvoke({"messages": [{"role": "user", "content": question}]})

        for message in resultat["messages"] :
            message.pretty_print()
asyncio.run(main())