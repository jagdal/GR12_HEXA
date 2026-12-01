# Service IA de l'équipe Data

API FastAPI hors de l'application principale (ADR 0005). Swagger :
http://localhost:8000/docs. Toutes les routes exigent l'en-tête `X-API-Key`.

| Route                        | Rôle                                                                 |
| ---------------------------- | -------------------------------------------------------------------- |
| `POST /answer`               | Réponse libre d'Ollama à une question                                |
| `POST /recommander`          | Description libre d'une boutique → 3 formules Givaudan + ingrédients |
| `POST /recommander/curseurs` | 5 curseurs (0 à 10) → même résultat, sans LLM, instantané            |

## Prérequis

| Outil                 | Version                    | Pourquoi                                                                                  |
| --------------------- | -------------------------- | ----------------------------------------------------------------------------------------- |
| Python                | 3.12 (minimum 3.11)        | Langage du service ; pandas 3 exige 3.11 ou plus (`.python-version`)                      |
| Dépendances Python    | `requirements.txt`, figées | Mêmes versions pour toute l'équipe ; installation vérifiée dans un venv vide              |
| Ollama + `qwen2.5:3b` | modèle d'environ 2 Go      | Exécute le modèle de langage en local ; inutile pour les tests et `/recommander/curseurs` |
| Git                   | toute version récente      | Récupérer le dépôt                                                                        |

Secrets et réglages : `.env.example` les documente, sans valeur réelle. Seule
`API_KEY` est un secret ; elle se partage hors de Git.

## Démarrer

```sh
cd ai
python -m venv .venv && source .venv/bin/activate   # Windows : .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                # puis renseigner API_KEY
ollama pull qwen2.5:3b
uvicorn main:app --env-file .env --port 8000
```

## Modèle de recommandation (`reco/`)

Une boutique décrit l'odeur qu'elle veut. Ollama (`MODEL`, le modèle unique du
service, par défaut `qwen2.5:3b`) traduit la phrase en 5 notes :
chaleur, fraîcheur, floral, boisé, intensité. Le code calcule ensuite la
distance avec le profil de chaque formule et renvoie les plus proches. Le LLM ne
choisit jamais la fragrance.

| Étape           | Module          | Commande                   |
| --------------- | --------------- | -------------------------- |
| A. Nettoyage    | `nettoyage.py`  | `python -m reco.preparer`  |
| B. Profils      | `profils.py`    | (incluse ci-dessus)        |
| C. Lecture LLM  | `extraction.py` | —                          |
| D. Distance     | `moteur.py`     | —                          |
| E. Entraînement | `entrainer.py`  | `python -m reco.entrainer` |
| E. Test         | `evaluer.py`    | `python -m reco.evaluer`   |

Les données nettoyées (`data/processed/`) et le modèle entraîné
(`models/modele_reco.json`) sont versionnés : l'API fonctionne sans relancer ces
commandes. Les relancer seulement si les CSV de `data/raw/` changent.

Résultat sur 14 boutiques jamais vues (`reports/evaluation_test.md`) : une
formule pertinente dans le top 3 pour 9 cas sur 14 (64 %), contre 57 % pour une
référence par mots-clés sans IA.

Tests (sans LLM) : `python -m pytest tests -q`.

## Utilisation par le site (ADR 0007)

Le site n'appelle pas ce service : `api/src/reco.ts` reprend le moteur en
TypeScript et lit les données dans PostgreSQL. Après `reco.preparer` ou
`reco.entrainer`, régénérer les données de la base :

```sh
python -m reco.exporter_sql   # écrit db/init/006-givaudan-seed.sql
```

Toute modification de `moteur.py` ou `extraction.py` est à reporter dans
`api/src/reco.ts`. Écart connu : la consigne de lecture de `api/src/reco.ts` a
une phrase de plus que celle d'`extraction.py`, d'où des notes un peu
différentes ; la proposition ci-dessous les aligne.

Le service utilise un seul réglage de modèle, `MODEL`. Si votre `ai/.env` date
d'avant ce changement : mettez `MODEL=qwen2.5:3b` et supprimez `RECO_MODEL`.

### Proposition : un seul modèle pour tout le site

L'équipe Data propose que le site n'utilise plus qu'un seul modèle, qui comprend
les messages, lit les demandes et rédige les réponses ; le calcul choisit
toujours les formules. Ce n'est pas encore dans le site : explication, résultats
mesurés et patch prêt à appliquer, à valider avec l'équipe product, dans
[`propositions/modele-unique/`](propositions/modele-unique/). Le jeu de messages
de test est `data/eval/cas_conversation.csv`.

Les notes des familles olfactives et les familles ajoutées à la main
(`reco/referentiels.py`) sont des choix de l'équipe, à faire valider par un
parfumeur Givaudan.
