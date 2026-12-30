from langchain.tools import tool 

TICKETS = {
    "INC-1042": "Wi-Fi instable, statut : clôturé",
    "INC-1038": "Imprimante bloquée, statut : en cours",
}

@tool 
def consulter_ticket(numero: str) -> str : 
    """Donne le sujet et le statut d'un ticket à partir de son numéro, par exemple INC-1042."""
    if numero not in TICKETS : 
        return f" Le ticket {numero} n'existe pas "
    return TICKETS[numero]

print("Nom : " , consulter_ticket.name)
print("Description : ", consulter_ticket.description)
print("Paramètres : " , consulter_ticket.args)

print("Resultat : ", consulter_ticket.invoke("INC-1042"))