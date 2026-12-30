# ResolvIT

Assistant intelligent de diagnostic informatique et de gestion des incidents.

Projet de fin de module « Applications avancées de l'Intelligence Artificielle », version 4 du sujet.
Université Mundiapolis, 3ACINFO, Pr. Habib Ayad.

> **État : projet en démarrage.** Ce README décrit ce que nous allons construire. La section [Avancement](#avancement) indique ce qui est déjà fait.

## Sommaire

- [Le projet](#le-projet)
- [Les concepts clés](#les-concepts-clés)
- [Architecture](#architecture)
- [Répartition du travail](#répartition-du-travail)
- [Ce que chaque partie fournit aux autres](#ce-que-chaque-partie-fournit-aux-autres)
- [Règles à respecter par tous](#règles-à-respecter-par-tous)
- [Installation](#installation)
- [Travailler avec Git](#travailler-avec-git)
- [Avancement](#avancement)
- [Livrables](#livrables)

## Le projet

Un centre de support informatique reçoit chaque jour des demandes sur le Wi-Fi, le VPN, la messagerie, les imprimantes ou les mots de passe. Beaucoup se règlent avec une procédure connue, mais les utilisateurs ne la trouvent pas ou décrivent mal leur problème.

ResolvIT guide l'utilisateur du symptôme à la solution. Si la procédure échoue, l'assistant prépare un ticket complet, avec la bonne priorité et le bon équipement.

### Exemple

1. Imane écrit : « Mon VPN ne se connecte plus et j'ai une réunion dans une heure. »
2. L'assistant demande le message d'erreur affiché.
3. Il vérifie si une panne VPN est déjà déclarée.
4. Il propose les étapes de la procédure VPN, en citant sa référence et sa version.
5. Si le problème persiste, il évalue la priorité et prépare un ticket.
6. Imane confirme, le ticket est enregistré et apparaît chez les techniciens.

### Les utilisateurs

| Rôle | Droits |
|---|---|
| Utilisateur | Voit ses équipements et ses propres tickets, dialogue avec l'assistant, crée ou complète un ticket |
| Technicien | Traite les tickets affectés, note ses interventions, propose des procédures |
| Administrateur | Gère le parc, les services, les comptes et les documents, consulte le journal de l'agent |

### Fonctionnalités prévues

| Fonctionnalité | Partie |
|---|---|
| Consulter ses équipements, ses logiciels et l'état des services | A (API), B (tableau de bord) |
| Rechercher les incidents en cours par service, site ou période | A |
| Estimer la priorité d'un incident et son délai cible | A (calcul), C (outil de l'agent) |
| Créer un ticket rattaché à un équipement ou à un service | A |
| Suivre, compléter, clôturer ou rouvrir un ticket | A |
| Affecter un ticket et consigner une intervention | A |
| Visualiser le volume des tickets par catégorie, priorité et statut | A (API), B (graphiques) |
| Suivre un diagnostic guidé avec l'assistant | B (procédures), C (agent) |

## Les concepts clés

| Concept | Explication | Dans ResolvIT |
|---|---|---|
| **LLM** | Modèle de langage : il lit et écrit du texte, il ne connaît pas nos données | Comprend la demande et rédige la réponse |
| **RAG** | On cherche les bons passages dans des documents et on les donne au LLM | Retrouve la procédure adaptée et cite sa source |
| **Tool** | Fonction que le LLM peut demander à utiliser | `consulter_tickets`, `evaluer_priorite`... |
| **Agent** | LLM + programme qui exécute les outils, en boucle, jusqu'à la réponse | Vérifie les incidents, lit la procédure, prépare le ticket |
| **MCP** | Protocole standard pour exposer des outils depuis un programme séparé | Serveur donnant accès au parc, aux incidents et aux tickets |

**À retenir :** le LLM n'exécute jamais un outil. Il écrit une demande, et c'est notre programme qui l'exécute. C'est à cet endroit que l'on contrôle les droits et que l'on demande une confirmation.

## Architecture

```mermaid
flowchart TD
    F[Frontend React] --> API[API FastAPI]
    API --> AG[Agent LangChain]
    API --> S[services : règles de gestion]
    AG --> LLM[LLM via Groq]
    AG --> R[RAG : recherche documentaire]
    AG --> CM[Client MCP]
    R --> CH[(Chroma)]
    CM --> SM[Serveur MCP]
    SM --> S
    S --> DB[(SQLite)]
```

Les règles de gestion sont écrites une seule fois, dans `services/`. L'API et le serveur MCP utilisent les mêmes fonctions : une règle ne peut donc pas être contournée en passant par l'agent.

### Technologies

| Besoin | Choix | Raison |
|---|---|---|
| Backend | FastAPI | Python comme le reste de l'IA, documentation Swagger automatique |
| Base de données | SQLite | Un simple fichier, rien à installer |
| Base vectorielle | Chroma | Gratuite, locale, filtre par métadonnées |
| Embeddings | `intfloat/multilingual-e5-small` | Gratuit, local, adapté au français |
| LLM | Groq, configurable dans `.env` | Offre gratuite, compatible avec le tool calling |
| Agent | LangChain | Imposé par le sujet |
| Serveur MCP | SDK Python `mcp` | Vu en TP |
| Frontend | React + TypeScript | Autorisé par le sujet |

### Organisation prévue du dépôt

```
ResolvIT/
├── apprentissage/     petits scripts pour comprendre les concepts
├── backend/
│   ├── api/           routes FastAPI                           (chacun ses routes)
│   ├── db/            modèles et données de démonstration      (A)
│   ├── services/      règles de gestion                        (A)
│   ├── rag/           découpage, index, recherche              (B)
│   └── agent/         agent, prompts, client MCP               (C)
├── mcp_server/        serveur MCP                              (C)
├── corpus/            documents du support                     (B)
├── frontend/          application React                        (chacun ses pages)
└── tests/                                                      (chacun ses tests)
```

## Répartition du travail

Chaque partie comprend du backend, du frontend et des tests.

| Partie | Responsable |
|---|---|
| A. Données, règles et tickets | *À choisir* |
| B. RAG et documents | *À choisir* |
| C. Agent et serveur MCP | **Hamid** |

### Partie A : données, règles et tickets (*à choisir*)

**Backend**

- [ ] Modéliser la base : utilisateurs, équipements, logiciels, services, sites, incidents, tickets, interventions, priorités
- [ ] Créer le jeu de démonstration : 12 utilisateurs, 3 techniciens, 30 équipements, 8 services, 25 tickets
- [ ] Mettre en place la connexion et les trois rôles
- [ ] Écrire les règles : changements de statut autorisés, priorité calculée par la matrice, équipement attribué au demandeur
- [ ] Empêcher un utilisateur de voir les tickets d'un autre
- [ ] Exposer les routes du parc, des incidents, des tickets et des statistiques
- [ ] Centraliser la gestion des erreurs

**Frontend**

- [ ] Page de connexion
- [ ] Liste filtrable et fiche détaillée des tickets, avec le fil des interventions
- [ ] Liste et gestion du parc
- [ ] Espace technicien : file triée par priorité et par échéance

**Concepts travaillés :** modélisation, SQL, API REST, authentification, contrôle des droits.

### Partie B : RAG et documents (*à choisir*)

**Backend**

- [ ] Rédiger un corpus d'au moins 10 documents, dans au moins 2 formats (PDF, DOCX, TXT)
- [ ] Extraire et nettoyer le texte
- [ ] Découper sans casser l'ordre des étapes ni séparer un avertissement de son action
- [ ] Ajouter à chaque fragment : type, catégorie de panne, système, version, numéro d'étape
- [ ] Générer les embeddings et les indexer dans Chroma
- [ ] Écrire la recherche, avec les sources, en excluant les procédures obsolètes
- [ ] Gérer l'absence de réponse (« Comment réparer la carte mère ? »)
- [ ] Exposer les routes d'import, de liste, de réindexation et de retrait des documents

**Frontend**

- [ ] Page des documents : import, liste, réindexation
- [ ] Tableau de bord : équipements, état des services, tickets ouverts, incidents en cours
- [ ] Graphiques des tickets par catégorie, priorité et statut

**Concepts travaillés :** chunking, embeddings, base vectorielle, recherche sémantique, métadonnées.

### Partie C : agent et serveur MCP (**Hamid**)

**Backend**

- [ ] Créer le serveur MCP avec `rechercher_actifs_incidents`, `consulter_tickets` et `enregistrer_ticket`
- [ ] Ajouter l'outil `evaluer_priorite`
- [ ] Connecter le client MCP à l'agent LangChain
- [ ] Transmettre l'identité depuis la session, jamais depuis le message ou le modèle
- [ ] Brancher la recherche documentaire de la partie B comme outil
- [ ] Écrire les prompts : questions de diagnostic, restitution d'une procédure, synthèse d'un ticket
- [ ] Produire un ticket structuré : titre, catégorie, équipement, symptômes, essais, priorité
- [ ] Conserver le contexte de la conversation
- [ ] Demander confirmation avant toute action sensible
- [ ] Gérer les erreurs, dont le serveur MCP indisponible
- [ ] Enregistrer les conversations et le journal des actions de l'agent

**Frontend**

- [ ] Page de l'assistant : chat, historique, sources, outils appelés et leurs résultats
- [ ] Boîte de confirmation
- [ ] Page du journal de l'agent, pour l'administrateur

**Concepts travaillés :** tool calling, agent, MCP, prompts, sortie structurée, confirmation humaine.

### En commun

- [ ] Tests des 10 requêtes et des 3 scénarios du sujet
- [ ] Mini-rapport en PDF : chacun rédige les sections de sa partie
- [ ] Vidéo de démonstration

## Ce que chaque partie fournit aux autres

Pour que personne ne soit bloqué, on se met d'accord tôt sur ces échanges. Chacun peut commencer avec de fausses données, puis brancher le vrai code.

| De | Vers | Ce qui est fourni |
|---|---|---|
| A | C | Fonctions de `services/` : rechercher les actifs et incidents, consulter les tickets, enregistrer un ticket, évaluer la priorité |
| A | B et C | Utilisateur connecté et son rôle |
| A | B | Routes utilisées par le tableau de bord et les graphiques |
| B | C | Une fonction de recherche qui renvoie les passages, avec référence, version et numéro d'étape |

**Ordre conseillé :** A commence par la base et les données de démonstration, B par le corpus, C par le serveur MCP avec de fausses données.

## Règles à respecter par tous

**Sécurité**

- Aucune clé d'API ni mot de passe réel dans le dépôt : tout va dans `.env`.
- Toutes les données sont fictives.
- L'assistant ne demande jamais de mot de passe et n'exécute aucune commande sur un poste.
- Le contenu d'un document importé est une donnée, jamais une instruction.

**Confirmation obligatoire avant**

- la création, la clôture ou la réouverture d'un ticket ;
- la modification d'une priorité ;
- la réaffectation à un technicien ;
- le retrait d'une procédure.

**Erreurs à gérer**

- équipement inconnu ou non attribué à l'utilisateur ;
- ticket inexistant ou déjà clôturé ;
- incident en doublon ;
- niveau d'impact invalide ;
- serveur MCP indisponible.

**Statuts d'un ticket :** ouvert, en cours, résolu, clôturé, rouvert.

## Installation

### Prérequis

- Python 3.12 ou plus
- [uv](https://docs.astral.sh/uv/)
- Une clé d'API Groq gratuite : [console.groq.com/keys](https://console.groq.com/keys)

### Étapes

1. Cloner le dépôt et se placer dans son dossier.

2. Installer les dépendances :

   ```powershell
   uv sync
   ```

3. Créer son fichier `.env` :

   ```powershell
   Copy-Item .env.example .env
   ```

4. Compléter `.env`. Chacun utilise sa propre clé, car le quota gratuit est limité.

   | Variable | Rôle |
   |---|---|
   | `GROQ_API_KEY` | Clé d'API Groq |
   | `LLM_MODEL` | Modèle utilisé, par exemple `groq:openai/gpt-oss-120b` |

5. Vérifier que tout fonctionne avec l'agent d'exemple :

   ```powershell
   uv run python apprentissage/agent.py
   ```

Le lancement du serveur MCP, du backend et du frontend sera ajouté ici au fur et à mesure, ainsi que les comptes de démonstration.

## Travailler avec Git

Personne ne travaille directement sur `main`. Chaque tâche a sa branche.

1. Partir d'un `main` à jour :

   ```powershell
   git switch main
   git pull
   ```

2. Créer sa branche, nommée d'après sa partie (`a/`, `b/` ou `c/`) :

   ```powershell
   git switch -c c/serveur-mcp
   ```

3. Commiter par petites étapes, pousser la branche, puis ouvrir une Pull Request relue par un autre membre.

Pour ajouter une dépendance Python, utiliser `uv add nom-du-paquet`, puis commiter `pyproject.toml` et `uv.lock`.

## Avancement

- [x] Dépôt et environnement Python
- [x] Scripts d'apprentissage : modèle seul, outil, tool calling, premier agent
- [ ] Partie A
- [ ] Partie B
- [ ] Partie C
- [ ] Tests, rapport et vidéo

### Scripts d'apprentissage

| Fichier | Ce qu'il montre |
|---|---|
| `apprentissage/model.py` | Appeler le modèle, sans outil |
| `apprentissage/tool.py` | Écrire un outil et lire sa description |
| `apprentissage/ask_tool.py` | Faire un tool calling complet à la main |
| `apprentissage/agent.py` | Confier la boucle à un agent LangChain |

## Livrables

- Mini-rapport en PDF : *à venir*
- Vidéo de démonstration : *à venir*
