from backend.rag.decoupage import decouper_en_fragments


def test_les_etapes_gardent_leur_ordre():
    """Vérifie que les étapes sont séparées et restent dans leur ordre d'origine."""
    blocs = [{
        "type": "page_pdf",
        "page": 2,
        "texte": (
            "Étape 1 – Vérifier le réseau\n"
            "Action : ouvrir les réglages.\n"
            "Étape 2 – Relancer la connexion\n"
            "Action : réessayer une fois."
        ),
    }]

    fragments = decouper_en_fragments(blocs, "exemple.pdf")
    etapes = [f for f in fragments if f["type"] == "etape"]

    assert [f["numero_etape"] for f in etapes] == [1, 2]
    assert "ouvrir les réglages" in etapes[0]["texte"]
    assert "réessayer une fois" in etapes[1]["texte"]


def test_l_avertissement_reste_avec_son_etape():
    """Vérifie qu’un avertissement n’est pas séparé de l’étape concernée."""
    blocs = [{
        "type": "paragraphe",
        "texte": (
            "Étape 3 – Oublier le réseau\n"
            "AVERTISSEMENT : noter les identifiants avant cette action.\n"
            "Action : supprimer le profil réseau enregistré."
        ),
    }]

    fragments = decouper_en_fragments(blocs, "exemple.docx")
    etape = next(f for f in fragments if f["type"] == "etape")

    assert "AVERTISSEMENT" in etape["texte"]
    assert "supprimer le profil" in etape["texte"]


def test_le_numero_de_page_pdf_est_conserve():
    """Vérifie que le fragment extrait d’un PDF garde son numéro de page."""
    blocs = [{
        "type": "page_pdf",
        "page": 4,
        "texte": "Étape 5 – Vérifier le résultat\nRésultat attendu : connexion rétablie.",
    }]

    fragments = decouper_en_fragments(blocs, "exemple.pdf")
    etape = next(f for f in fragments if f["type"] == "etape")

    assert etape["pages"] == [4]
    assert etape["fichier_source"] == "exemple.pdf"