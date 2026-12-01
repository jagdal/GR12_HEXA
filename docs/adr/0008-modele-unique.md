# 0008. Utiliser un seul modèle de langage, qwen2.5:3b

- Statut : proposée
- Date : 2026-12-01
- Décideurs : équipe projet

## Contexte

L'API appelait deux modèles : `llama3.2:1b` (`AI_MODEL`) pour le chat, et
`qwen2.5:3b` (`RECO_MODEL`, ADR 0007) pour lire les demandes de recommandation.
Il fallait donc télécharger et charger deux modèles, alors que `llama3.2:1b`
n'a jamais été mesuré par le benchmark de l'équipe Data. Ce benchmark a retenu
`qwen2.5:3b` : 97 % de bonnes réponses et aucune réponse inventée sur les
questions pièges. Le service Python `ai/` utilise déjà ce seul modèle (`MODEL`).

## Options

1. Garder deux modèles : rien à changer, mais deux téléchargements, deux
   modèles en mémoire et un chat confié à un modèle non évalué.
2. Un seul modèle, `qwen2.5:3b`, pour tout : une seule variable, un seul
   téléchargement (environ 2 Go), le modèle évalué partout ; un peu plus lent
   que `llama3.2:1b` pour le chat.

## Décision

Nous choisissons l'option 2. `AI_MODEL=qwen2.5:3b` sert au chat et à la
recommandation ; la variable `RECO_MODEL` est supprimée. Cette décision remplace
le modèle `llama3.2:1b` des ADR 0002 et 0004, et `RECO_MODEL` de l'ADR 0007.
Le reste de ces décisions est inchangé : API compatible OpenAI, Ollama en local,
budget nul.

## Conséquences

- Positives : un seul modèle à installer et à garder en mémoire ; le même
  modèle que l'évaluation de l'équipe Data, dans l'API comme dans `ai/`.
- Négatives, à accepter : les réponses du chat sont un peu plus lentes ; chaque
  `api/.env` existant doit passer à `AI_MODEL=qwen2.5:3b` et perdre la ligne
  `RECO_MODEL`.
- À revoir si : le chat devient trop lent pour la démonstration, ou si un autre
  modèle fait mieux au benchmark de l'équipe Data.
