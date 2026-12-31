from mcp.server import MCPServer

mcp = MCPServer("ResolvIT")


TICKETS = {
    "INC-1042": "Wi-Fi instable, statut : clôturé",
    "INC-1038": "Imprimante bloquée, statut : en cours",
}


@mcp.tool()
def consulter_ticket(numero: str) -> str : 
    """Donne le sujet et le statut d'un ticket à partir de son numéro, par exemple INC-1042."""
    if numero not in TICKETS : 
        return f"Le ticket {numero} n'existe pas."

    return TICKETS[numero]

if __name__ == "__main__" :
    mcp.run()