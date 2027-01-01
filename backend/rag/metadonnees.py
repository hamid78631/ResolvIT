import re
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

from docx import Document
from pypdf import PdfReader


def normaliser_valeur(valeur: str) -> str:
    """Nettoie les espaces d’une valeur de métadonnée."""
    return re.sub(r"\s+", " ", valeur).strip()


def lire_statut_document(chemin: Path) -> str:
    """Lit statut_document dans les propriétés personnalisées du fichier."""
    if chemin.suffix.lower() == ".pdf":
        metadata = PdfReader(str(chemin)).metadata
        statut = metadata.get("/statut_document") if metadata else None

    elif chemin.suffix.lower() == ".docx":
        with ZipFile(chemin) as archive:
            contenu = archive.read("docProps/custom.xml")

        racine = ET.fromstring(contenu)
        statut = None

        for propriete in racine:
            if propriete.attrib.get("name") == "statut_document":
                valeur = next(iter(propriete), None)
                statut = valeur.text if valeur is not None else None
                break
    else:
        raise ValueError(f"Format non pris en charge : {chemin.suffix}")

    if not statut:
        raise ValueError(f"statut_document absent : {chemin.name}")

    return normaliser_valeur(str(statut))


def extraire_champs_docx(chemin: Path) -> dict[str, str]:
    """Lit les champs descriptifs dans le premier tableau d’un DOCX."""
    document = Document(chemin)
    champs = {}

    correspondances = {
        "référence": "reference",
        "version": "version",
        "catégorie": "categorie",
        "systèmes concernés": "systeme",
    }

    for tableau in document.tables:
        for ligne in tableau.rows:
            if len(ligne.cells) < 2:
                continue

            nom = normaliser_valeur(ligne.cells[0].text).casefold()
            valeur = normaliser_valeur(ligne.cells[1].text)

            if nom in correspondances and valeur:
                champs[correspondances[nom]] = valeur

    return champs


def extraire_champ_pdf(texte: str, debut: str, fin: str) -> str:
    """Extrait la valeur située entre deux libellés dans le texte de la page PDF."""
    motif = rf"{re.escape(debut)}\s*(.*?)\s*(?={re.escape(fin)})"
    resultat = re.search(motif, texte, flags=re.IGNORECASE | re.DOTALL)

    if not resultat:
        raise ValueError(f"Champ PDF introuvable : {debut}")

    return normaliser_valeur(resultat.group(1))


def extraire_champs_pdf(chemin: Path) -> dict[str, str]:
    """Lit référence, version, catégorie et système sur la première page PDF."""
    lecteur = PdfReader(str(chemin))
    texte = lecteur.pages[0].extract_text() or ""

    return {
        "reference": extraire_champ_pdf(texte, "Référence", "Version"),
        "version": extraire_champ_pdf(texte, "Version", "Date"),
        "categorie": extraire_champ_pdf(
            texte,
            "Catégorie",
            "Systèmes concernés",
        ),
        "systeme": extraire_champ_pdf(
            texte,
            "Systèmes concernés",
            "Symptômes visés",
        ),
    }


def lire_metadonnees_document(chemin: Path) -> dict[str, str]:
    """Retourne les métadonnées d’un DOCX ou PDF dans un format commun."""
    if chemin.suffix.lower() == ".docx":
        champs = extraire_champs_docx(chemin)
    elif chemin.suffix.lower() == ".pdf":
        champs = extraire_champs_pdf(chemin)
    else:
        raise ValueError(f"Format non pris en charge : {chemin.suffix}")

    attendus = {"reference", "version", "categorie", "systeme"}
    manquants = attendus - champs.keys()
    if manquants:
        raise ValueError(
            f"Métadonnées manquantes dans {chemin.name} : "
            f"{', '.join(sorted(manquants))}"
        )

    return {
        "source": chemin.name,
        "format": chemin.suffix.lower().lstrip("."),
        "type_document": "procedure_support",
        **champs,
        "statut_document": lire_statut_document(chemin),
    }


def ajouter_metadonnees_aux_fragments(
    fragments: list[dict],
    chemin: Path,
) -> list[dict]:
    """Attache les métadonnées communes du document à tous ses fragments."""
    metadonnees = lire_metadonnees_document(chemin)

    for fragment in fragments:
        fragment["metadata"] = {
            **metadonnees,
            "numero_etape": fragment.get("numero_etape"),
            "pages": fragment.get("pages", []),
        }

    return fragments