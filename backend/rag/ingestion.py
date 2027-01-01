from pathlib import Path

from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from pypdf import PdfReader

from backend.rag.decoupage import decouper_en_fragments
from backend.rag.metadonnees import ajouter_metadonnees_aux_fragments


def extraire_docx(chemin: Path) -> list[dict]:
    """Extrait, dans l'ordre, les paragraphes et les tableaux d'un fichier DOCX."""
    document = Document(chemin)
    blocs = []

    for element in document.element.body.iterchildren():
        if isinstance(element, CT_P):
            paragraphe = Paragraph(element, document)
            texte = paragraphe.text.strip()

            if texte:
                blocs.append({"type": "paragraphe", "texte": texte})
        
        elif isinstance(element, CT_Tbl):
            tableau = Table(element, document)

            for ligne in tableau.rows:
                cellules = [cellule.text.strip() for cellule in ligne.cells]
                texte = " | ".join(cellules)


                if texte.strip(" |"):
                    blocs.append({"type":"tableau", "texte": texte})
    return blocs


def extraire_pdf(chemin: Path) -> list[dict]:
    """Extrait le texte de chaque page PDF et conserve son numero de page."""
    lecteur = PdfReader(chemin)
    blocs = []

    for numero, page in enumerate(lecteur.pages, start=1):
        texte = (page.extract_text() or "").strip()

        if texte:
            blocs.append({
                "type": "page_pdf",
                "page": numero,
                "texte": texte
            })
    return blocs



def extraire_corpus(dossier: Path) -> dict[str, list[dict]]:
    """Extrait les fichiers DOCX et PDF d'un dossier, triés par nom."""
    resultat = {}

    for chemin in sorted(dossier.iterdir()):
        if chemin.suffix.lower() == ".docx":
            resultat[chemin.name] = extraire_docx(chemin)
        elif chemin.suffix.lower() == ".pdf":
            resultat[chemin.name] = extraire_pdf(chemin)

    return resultat



def traiter_corpus(dossier: Path) -> dict[str, list[dict]]:
    """Extrait puis decoupe chaque document trouve dans le dossier du corpus."""
    blocs_par_fichier = extraire_corpus(dossier)
    fragments_par_fichier = {}

    for nom_fichier, blocs in blocs_par_fichier.items():
        chemin_fichier = dossier / nom_fichier
        fragments = decouper_en_fragments(blocs, nom_fichier)
        fragments = ajouter_metadonnees_aux_fragments(fragments, chemin_fichier)
        fragments_par_fichier[nom_fichier] = fragments

    return fragments_par_fichier


if __name__ == "__main__":
    dossier_corpus = Path(__file__).resolve().parents[2] / "corpus"
    resultats = traiter_corpus(dossier_corpus)

    print(f"{len(resultats)} documents traités")
    for nom_fichier, fragments in resultats.items():
        print(f"{nom_fichier}: {len(fragments)} fragments")



