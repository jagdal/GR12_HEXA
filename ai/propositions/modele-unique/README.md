# Proposition : un seul modèle de langage pour tout le site

Proposition de l'équipe Data, **pas encore intégrée au site**. Elle touche des
fichiers des équipes `product` et `tech-leads` : elle est livrée sous forme de
patch, à appliquer seulement avec leur accord.

## Pourquoi

Aujourd'hui, chaque message du commerçant appelle deux modèles :
`llama3.2:1b` pour le chat, qui reformule sans pouvoir parler des parfums, et
`qwen2.5:3b` pour lire la demande en 5 notes. `llama3.2:1b` n'a jamais été
mesuré par le benchmark de l'équipe Data, qui a retenu `qwen2.5:3b` parce qu'il
n'invente pas.

## Ce que fait la proposition

Un seul modèle, `qwen2.5:3b` (`AI_MODEL`), intervient à trois moments :

1. **Comprendre** le message : demande, ajustement (« plus boisé »), question
   ou autre (« Bonjour »).
2. **Lire** la demande en 5 notes, avec la même consigne que
   `ai/reco/extraction.py` (l'écart actuel entre Python et TypeScript disparaît).
3. **Répondre** : présenter la sélection, répondre aux questions, donner une
   définition à partir d'un glossaire écrit par l'équipe.

Le **calcul choisit toujours les formules**. Pour présenter une sélection, le
code écrit les faits (noms, ordre, pourcentages) et le modèle écrit
l'explication. Un garde-fou retire les phrases fausses (chiffre absent, formule
non proposée, prix donné à une formule, tutoiement). Chaque étape a un secours
sans modèle : l'assistant répond même si Ollama est arrêté.

## Résultats mesurés

Avec le vrai modèle, le 2026-11-30 (détail dans
[`evaluation_assistant.md`](evaluation_assistant.md)) :

| Mesure                                            | Résultat                                       |
| ------------------------------------------------- | ---------------------------------------------- |
| Lecture, 14 cas de test                           | top 3 64 %, top 1 43 % (comme le rapport Data) |
| Présentations exactes (noms, ordre, pourcentages) | 14 / 14                                        |
| Pièges refusés (prix des formules, chiffres)      | 6 / 6                                          |
| Ajustements dans le bon sens                      | 8 / 9                                          |
| Compréhension des messages                        | 30 / 30, sur le jeu qui a servi à la régler    |
| Temps de rédaction, une fois le modèle chargé     | environ 3 s                                    |

Limites : le français du modèle est parfois maladroit ; trois appels au modèle
par demande ; le glossaire est un choix de l'équipe, à faire valider par un
parfumeur.

## Fichiers touchés par le patch

| Équipe       | Fichiers                                                                                                                                                     |
| ------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `data`       | `api/src/reco.ts`, `api/src/ai.ts`, nouveaux `api/src/assistant.ts` et `api/scripts/evaluer.ts`                                                              |
| `product`    | nouveau `api/src/routes/assistant.ts`, `api/src/routes/chat.ts` supprimé, `api/src/index.ts`, `api/src/config.ts`, `api/.env.example`, 9 fichiers `web/src/` |
| `tech-leads` | `api/package.json` (commande `npm run evaluer`, revue obligatoire via `CODEOWNERS`)                                                                          |
| tous         | `README.md`, `AGENTS.md`, nouveau `docs/adr/0009-modele-unique.md` (0008 est déjà pris par le déploiement)                                                   |

## Appliquer le patch

Vérifié sans conflit sur `develop` au 2026-11-30 (après le commit #49). Depuis
un clone à jour, à la racine :

```sh
git switch develop && git pull
git switch -c feature/modele-unique
git apply ai/propositions/modele-unique/modele-unique.patch
npm run lint && npm run format:check && npm run build
```

Puis, dans `api/.env` : `AI_MODEL=qwen2.5:3b` et supprimer la ligne
`RECO_MODEL`. Relancer les mesures avec `npm run evaluer -w api` (Ollama et la
base démarrés) et ouvrir une pull request vers `develop`, avec la revue des
équipes `product` et `tech-leads`.
