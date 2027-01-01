import re
from pathlib import Path

from backend.rag.decoupage import decouper_en_fragments
from backend.rag.ingestion import extraire_docx, extraire_pdf
from backend.rag.metadonnees import (
    ajouter_metadonnees_aux_fragments,
    lire_metadonnees_document,
)


DOSSIER_CORPUS = Path(__file__).resolve().parents[1] / "corpus"


def fichiers_reels_du_corpus() -> list[Path]:
    """Retourne les vrais DOCX et PDF présents dans le corpus."""
    return sorted(
        fichier
        for fichier in DOSSIER_CORPUS.iterdir()
        if fichier.suffix.lower() in {".docx", ".pdf"}
    )


def extraire_blocs_reels(fichier: Path) -> list[dict]:
    """Extrait les blocs d’un vrai document DOCX ou PDF."""
    if fichier.suffix.lower() == ".docx":
        return extraire_docx(fichier)
    if fichier.suffix.lower() == ".pdf":
        return extraire_pdf(fichier)

    raise ValueError(f"Format non pris en charge : {fichier.suffix}")


def test_metadonnees_et_fragments_des_documents_reels():
    """Vérifie les métadonnées et les fragments de chaque document du corpus."""
    fichiers = fichiers_reels_du_corpus()
    assert len(fichiers) == 10

    champs_attendus = {
        "source",
        "format",
        "type_document",
        "reference",
        "categorie",
        "systeme",
        "version",
        "statut_document",
    }

    for fichier in fichiers:
        metadonnees = lire_metadonnees_document(fichier)

        assert champs_attendus <= metadonnees.keys()
        assert metadonnees["source"] == fichier.name
        assert metadonnees["format"] == fichier.suffix.lower().lstrip(".")
        assert metadonnees["reference"].startswith("RIT-PROC-")
        assert metadonnees["categorie"]
        assert metadonnees["systeme"]
        assert metadonnees["version"]
        assert metadonnees["statut_document"] == "en_vigueur"

        blocs = extraire_blocs_reels(fichier)
        fragments = decouper_en_fragments(blocs, fichier.name)
        fragments = ajouter_metadonnees_aux_fragments(fragments, fichier)

        assert blocs, f"Aucun texte extrait de {fichier.name}"
        assert fragments, f"Aucun fragment créé pour {fichier.name}"

        for fragment in fragments:
            metadata = fragment["metadata"]
            assert metadata["source"] == fichier.name
            assert metadata["statut_document"] == "en_vigueur"
            assert metadata["reference"] == metadonnees["reference"]
            assert metadata["version"] == metadonnees["version"]
            assert metadata["categorie"] == metadonnees["categorie"]
            assert metadata["systeme"] == metadonnees["systeme"]


def test_avertissements_reels_restent_avec_leur_etape():
    """Vérifie que les avertissements numérotés restent avec la bonne étape."""
    expression = re.compile(
        r"AVERTISSEMENT\s*\(étape\s*(\d+)\)",
        re.IGNORECASE,
    )
    avertissements_trouves = 0

    for fichier in fichiers_reels_du_corpus():
        blocs = extraire_blocs_reels(fichier)
        fragments = decouper_en_fragments(blocs, fichier.name)
        texte_source = "\n".join(bloc["texte"] for bloc in blocs)

        for numero in expression.findall(texte_source):
            avertissements_trouves += 1

            assert any(
                fragment["type"] == "etape"
                and fragment.get("numero_etape") == int(numero)
                and "AVERTISSEMENT" in fragment["texte"].upper()
                for fragment in fragments
            ), (
                f"Avertissement de l’étape {numero} séparé "
                f"dans {fichier.name}"
            )

    assert avertissements_trouves > 0, "Aucun avertissement numéroté trouvé"