import os

from dotenv import load_dotenv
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
model_with_tool = model.bind_tools([consulter_ticket])

messages = [{"role": "user", "content": "Où en est mon ticket INC-1042 ?"}]

reponse = model_with_tool.invoke(messages)
messages.append(reponse)

# Notre éxecute notre outil 
for appel in reponse.tool_calls : 
    resultat = consulter_ticket.invoke(appel)
    print("Résultat de l'appel à l'outil :", resultat.content)
    messages.append(resultat)

# Le modèle lit le résultat et répond
finale = model_with_tool.invoke(messages)
print("Texte :", finale.content)