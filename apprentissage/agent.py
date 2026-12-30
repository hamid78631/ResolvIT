import os

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.tools import tool

load_dotenv()

TICKETS = {
    "INC-1042": "Wi-Fi instable, statut : clôturé",
    "INC-1038": "Imprimante bloquée, statut : en cours",
}


@tool
def consulter_ticket(numero: str) -> str:
    """Donne le sujet et le statut d'un ticket à partir de son numéro, par exemple INC-1042."""
    if numero not in TICKETS:
        return f"Le ticket {numero} n'existe pas."
    return TICKETS[numero]


model = init_chat_model(os.environ["LLM_MODEL"])

agent = create_agent(
    model , 
    [consulter_ticket] ,
    system_prompt = "Tu es l'assistant du support informatique. Réponds en français, en deux phrases maximum."
)

question = "Ou sont mes tickets INC-1042 et INC-1038 ?"

reponse = agent.invoke({"messages": [{"role": "user", "content": question}]})

for message in reponse["messages"] : 
    message.pretty_print()