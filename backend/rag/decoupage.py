"""
    Ce module prépare les documents pour le RAG : il utilise LangChain pour les découper en morceaux de taille adaptée, 
    avec un chevauchement réglé, 
    tout en gardant le contexte des titres, des étapes et des métadonnées.
"""

import re


RE_ETAPE = re.compile(
    r"^\s*Étape\s+(\d+)\s*[–-]\s*(.+)$",
    re.IGNORECASE,
)

RE_SECTION = re.compile(r"^\s*(\d+)\.\s+(.+)$")


def normaliser_ligne(texte: str) -> str:
    """Réduit les espaces superflus sans supprimer le contenu de la ligne."""
    return re.sub(r"\s+", " ", texte).strip()


def decouper_en_fragments(
    blocs: list[dict],
    fichier_source: str,
    statut_document: str = "en_vigueur",
) -> list[dict]:
    """Regroupe les blocs extraits en fragments ordonnés d'étape ou de section."""
    fragments = []
    fragment_courant = None

    def terminer_fragment() -> None:
        """Ajoute le fragment courant à la liste s'il contient du texte."""
        nonlocal fragment_courant

        if fragment_courant and fragment_courant["lignes"]:
            fragment_courant["texte"] = "\n".join(
                fragment_courant.pop("lignes")
            )
            fragments.append(fragment_courant)

        fragment_courant = None

    def ajouter_page(page: int | None) -> None:
        """Ajoute le numéro de page au fragment courant, sans doublon."""
        if page is not None and page not in fragment_courant["pages"]:
            fragment_courant["pages"].append(page)

    for bloc in blocs:
        page = bloc.get("page")

        for ligne_brute in bloc["texte"].splitlines():
            ligne = normaliser_ligne(ligne_brute)
            if not ligne:
                continue

            correspondance_etape = RE_ETAPE.match(ligne)
            correspondance_section = RE_SECTION.match(ligne)

            if correspondance_etape:
                terminer_fragment()
                fragment_courant = {
                    "type": "etape",
                    "numero_etape": int(correspondance_etape.group(1)),
                    "titre": correspondance_etape.group(2),
                    "fichier_source": fichier_source,
                    "statut_document": statut_document,
                    "pages": [],
                    "lignes": [ligne],
                }
                ajouter_page(page)

            elif correspondance_section:
                terminer_fragment()
                fragment_courant = {
                    "type": "section",
                    "numero_section": int(correspondance_section.group(1)),
                    "titre": correspondance_section.group(2),
                    "fichier_source": fichier_source,
                    "statut_document": statut_document,
                    "pages": [],
                    "lignes": [ligne],
                }
                ajouter_page(page)

            else:
                if fragment_courant is None:
                    fragment_courant = {
                        "type": "contexte",
                        "fichier_source": fichier_source,
                    "statut_document": statut_document,
                        "pages": [],
                        "lignes": [],
                    }

                fragment_courant["lignes"].append(ligne)
                ajouter_page(page)

    terminer_fragment()
    return fragments
