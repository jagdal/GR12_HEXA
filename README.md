# Hackathon app

Application de démonstration composée d'un front web, d'une API Node.js,
d'une base PostgreSQL et d'un modèle de langage local via Ollama.

Ce guide décrit les commandes à effectuer depuis un clone neuf. Les commandes
Docker se lancent sur votre machine hôte, sauf indication contraire. Les
commandes npm se lancent dans le dev container. Les exemples utilisent un
terminal Bash (Linux, macOS, WSL ou Git Bash). Sur Windows, vous pouvez utiliser
un terminal WSL/Git Bash dans VS Code; si vous utilisez PowerShell, adaptez les
continuations de ligne `\` à sa syntaxe.

## 1. Prérequis

Installez les outils suivants :

- **Git**
- **Docker Desktop** sur Windows/macOS, ou **Docker Engine et Docker Compose
  v2** sur Linux
- **Ollama** (le modèle `qwen2.5:3b` se télécharge à l'étape 3)
- **Visual Studio Code**
- L'extension VS Code **Dev Containers**

Vérifiez que Docker fonctionne avant de continuer :

```sh
docker --version
docker compose version
docker info
git --version
code --version
```

`docker info` doit afficher les informations du moteur sans erreur. Si la
commande `code` n'existe pas, ouvrez VS Code manuellement et utilisez
**File > Open Folder...** après le clonage.

Le dev container fournit Node.js 24 et le client PostgreSQL. Compose démarre
PostgreSQL 17. Il n'est pas nécessaire d'installer Node.js ou PostgreSQL sur
votre machine hôte. Ollama, lui, doit tourner sur la machine hôte pour que
l'application puisse le joindre.

## 2. Cloner le dépôt

Sous Windows, le fichier `.gitattributes` du dépôt force les fins de ligne LF
(nécessaire pour Prettier, le hook `pre-commit` et le dev container). Si votre
Git a converti les fichiers en CRLF avant cette configuration, reclonez le dépôt
après avoir lancé `git config --global core.autocrlf input`.

Ouvrez un terminal sur votre machine hôte, puis exécutez :

```sh
git clone https://github.com/Hetic-Hackathon-Givaudan-2026-CAILLET/hackathon-app.git
cd hackathon-app
git status
```

La dernière commande doit indiquer une arborescence propre sur la branche par
défaut. Les prochaines commandes supposent que le terminal se trouve à la
racine du dépôt (`hackathon-app/`).

## 3. Démarrage recommandé avec VS Code Dev Containers

Depuis le terminal hôte, à la racine du dépôt :

```sh
code .
```

Dans VS Code :

1. Ouvrez la palette de commandes avec `Ctrl+Shift+P` (Windows/Linux) ou
   `Cmd+Shift+P` (macOS).
2. Saisissez **Dev Containers: Reopen in Container**, puis sélectionnez cette
   commande.
3. À la première ouverture, attendez que l'image soit construite et que
   `postCreateCommand` termine `npm ci`. Cette étape crée également
   `api/.env` depuis `api/.env.example`.
4. Vérifiez que le coin inférieur gauche de VS Code indique que vous êtes
   connecté au conteneur **Hackathon**.

Si la palette ne propose pas cette commande, installez l'extension **Dev
Containers** (identifiant `ms-vscode-remote.remote-containers`), puis rouvrez
le dossier et recommencez.

### Démarrer Ollama

Dans un terminal sur la machine hôte (pas dans le conteneur), téléchargez le
modèle (sans ouvrir de session de chat) :

```sh
ollama pull qwen2.5:3b
```

Vérifiez ensuite que le service Ollama répond (sur macOS et Windows,
l'application Ollama le lance automatiquement) :

```sh
curl http://localhost:11434/api/tags
```

Si la commande échoue, lancez `ollama serve` dans un terminal dédié et laissez-le
ouvert pendant l'utilisation de l'application.

**Linux avec Docker Engine :** par défaut, Ollama n'écoute que sur `127.0.0.1`
et le conteneur ne peut pas le joindre. Lancez-le à la place avec :

```sh
OLLAMA_HOST=0.0.0.0 ollama serve
```

(Si Ollama tourne comme service systemd, ajoutez
`Environment="OLLAMA_HOST=0.0.0.0"` avec `sudo systemctl edit ollama`, puis
`sudo systemctl restart ollama`.) Sur Windows et macOS avec Docker Desktop, rien
de plus n'est nécessaire.

Dans le terminal intégré de VS Code, vérifiez que le fichier de configuration
existe :

```sh
test -f api/.env && echo "api/.env existe" || echo "api/.env est absent"
```

Si le fichier est absent, créez-le à partir du modèle :

```sh
cp api/.env.example api/.env
```

La configuration utilise `http://host.docker.internal:11434/v1` et le modèle
`qwen2.5:3b`; aucune clé API n'est nécessaire. `api/.env` est ignoré par Git.

### Lancer l'application

Dans un terminal intégré de VS Code connecté au conteneur et à la racine du
dépôt, lancez :

```sh
npm run dev
```

Laissez cette commande tourner. Elle démarre simultanément l'API sur le port
`3000` et le front Vite sur le port `5173`. VS Code transfère ces ports vers
votre machine.

Ouvrez <http://localhost:5173> dans votre navigateur. L'indicateur doit
afficher `API OK` et la version de PostgreSQL. Les questions déjà présentes
sont des données d'exemple initialisées au premier démarrage de la base.

Pour arrêter les deux serveurs, retournez au terminal où `npm run dev` tourne
et faites `Ctrl+C`.

## 4. Démarrage en ligne de commande (sans Dev Containers dans VS Code)

Cette méthode utilise quand même Docker et Compose; elle permet de démarrer
l'application depuis un terminal si vous n'utilisez pas VS Code.

À la racine du dépôt, sur la machine hôte, validez d'abord la configuration et
construisez/démarrez les conteneurs :

```sh
docker compose config
docker compose up -d --build
docker compose ps
```

Attendez que le service `db` soit `healthy` :

```sh
docker compose ps
docker compose logs --tail=50 db
```

Installez les dépendances dans le conteneur de développement et créez le
fichier de configuration s'il n'existe pas :

```sh
docker compose exec -u node -w /workspace dev npm ci
docker compose exec -u node -w /workspace dev sh -c 'test -f api/.env || cp api/.env.example api/.env'
```

Ollama doit être installé et lancé sur la machine hôte, avec le modèle
`qwen2.5:3b` téléchargé (`ollama pull qwen2.5:3b`).
Le répertoire du projet est partagé avec le conteneur, donc `api/.env` est
visible des deux côtés.

Démarrez les serveurs au premier plan :

```sh
docker compose exec -u node -w /workspace dev npm run dev
```

Laissez cette commande tourner. **Attention :** dans cette méthode, aucun port
du conteneur `dev` n'est publié sur votre machine (seul VS Code transfère les
ports 3000 et 5173). `http://localhost:5173` n'est donc pas joignable depuis
votre navigateur. Pour vérifier que tout fonctionne, lancez les commandes de la
section 5 **dans le conteneur**, en préfixant chaque `curl` ainsi :

```sh
docker compose exec -u node dev curl -i http://localhost:3000/api/health
```

Pour utiliser le front dans le navigateur, préférez la méthode de la section 3
(VS Code Dev Containers). Pour arrêter les serveurs, faites `Ctrl+C`. Pour
arrêter les conteneurs sans supprimer la base :

```sh
docker compose down
```

## 5. Vérifier front, API, IA et PostgreSQL

Avec `npm run dev` toujours actif, exécutez les commandes suivantes depuis un
autre terminal. Avec la méthode de la section 3, elles peuvent être lancées sur
la machine hôte ou dans le terminal du conteneur (VS Code transfère le port
`3000`). Avec la méthode de la section 4, lancez-les dans le conteneur
(`docker compose exec -u node dev curl ...`).

### Santé de l'API et de la base

```sh
curl -i http://localhost:3000/api/health
```

Résultat attendu : statut HTTP `200` et un JSON contenant `"status":"ok"` ainsi
que la version PostgreSQL. Si cet appel échoue, vérifiez d'abord que les
conteneurs tournent et que la base est prête :

```sh
docker compose ps
docker compose logs --tail=100 db
```

### Lire les questions existantes

```sh
curl -i http://localhost:3000/api/questions
```

Résultat attendu : statut HTTP `200` et une liste JSON (les données initiales
sont insérées au premier démarrage de la base).

### Envoyer une question à l'IA et enregistrer la réponse

```sh
curl -i -X POST http://localhost:3000/api/questions \
  -H 'Content-Type: application/json' \
  -d '{"question":"Réponds en un mot : quelle est la capitale de la France ?"}'
```

Résultat attendu : statut HTTP `201` et un objet JSON avec `question`, une
`answer` non vide, et un identifiant. Cet appel utilise le modèle local
Ollama. Si la réponse est une erreur IA, vérifiez qu'Ollama tourne et que le
modèle est installé, puis arrêtez et relancez `npm run dev` pour recharger la
configuration.

### Confirmer l'enregistrement dans PostgreSQL

Sur la machine hôte, PostgreSQL est exposé sur le port `5433` (la configuration
évite ainsi le port hôte `5432`). Depuis le conteneur, PostgreSQL est joignable
à `db:5432`. Pour vérifier l'enregistrement avec `psql` dans le conteneur :

```sh
docker compose exec db psql -U app -d app \
  -c 'SELECT id, question, answer, created_at FROM questions ORDER BY id DESC LIMIT 5;'
```

La question envoyée doit apparaître en première ligne avec la réponse générée.
Les identifiants locaux de démonstration sont `app` / `app`; ne réutilisez pas
ces valeurs pour un déploiement exposé.

### Vérifier le catalogue du prototype Givaudan

```sh
curl -s http://localhost:3000/api/catalog | head -c 300
```

Résultat attendu : un JSON avec `axes`, `products`, `shopTypes`… Si l'API
répond `relation "axes" does not exist`, la base a été créée avant l'ajout des
tables du prototype : suivez « Ajouter les tables du prototype à une base
existante » en section 8.

Les autres routes (`/api/me`, `/api/shop`, `/api/orders`) exigent un en-tête
`X-Customer-Id` contenant un UUID, que le front génère et conserve dans le
navigateur :

```sh
curl -s http://localhost:3000/api/orders \
  -H 'X-Customer-Id: 11111111-2222-4333-8444-555555555555'
```

Résultat attendu : la commande fictive `2026-0412`, créée au premier appel.

### Tester le chatbot du prototype

```sh
curl -s -X POST http://localhost:3000/api/chat \
  -H 'Content-Type: application/json' \
  -d '{"message":"Je tiens un spa et je veux une ambiance calme et douce","hint":{"type":"spa","ambiance":["apaisant","doux"]}}'
```

Résultat attendu : un JSON `{"reply":"…","type":"spa"}`, en 2 à 10 secondes
selon la machine (le premier appel charge le modèle). `hint` est facultatif : le
front y envoie ce que son analyse par mots-clés a déjà repéré. L'appel utilise
le même Ollama que `/api/questions`. S'il est éteint, l'API répond `502` et le
front continue avec l'analyse par mots-clés seule.

## 6. Contrôles de qualité et build

Dans un terminal à la racine du dépôt, connecté au dev container :

```sh
npm run lint
npm run format:check
npm run build
```

Chaque commande doit se terminer avec le code de sortie `0`. `npm run build`
compile l'API TypeScript puis construit les fichiers statiques du front dans
`web/dist/`.

Pour appliquer automatiquement Prettier au dépôt :

```sh
npm run format
```

Avant un commit, le hook `pre-commit` lance `lint-staged` sur les fichiers
préparés. Pour le vérifier avec vos propres changements :

```sh
git status
git add <fichier-modifie>
git commit -m "Décrire le changement"
```

Si ESLint ou Prettier échoue, le hook refuse le commit. Corrigez le problème,
puis répétez `git add` et `git commit`.

## 7. Cycle de contribution GitHub

Créez une branche de travail depuis `develop` :

```sh
git switch develop
git pull --ff-only
git switch -c feature/nom-du-changement
```

Après vos modifications, vérifiez et commitez :

```sh
npm run lint
npm run format:check
npm run build
git status
git add <fichiers-a-commiter>
git commit -m "Décrire le changement"
```

Poussez la branche et ouvrez une pull request vers `develop` :

```sh
git push -u origin feature/nom-du-changement
```

Sur GitHub, créez une pull request avec `develop` comme branche de destination.
Vérifiez que le check **CI / qualite** est terminé avec succès et demandez les
revues prévues par l'équipe. Ne fusionnez pas si un check requis est rouge.

## 8. Base de données : accès et dépannage

État des services :

```sh
docker compose ps
```

Journaux des services :

```sh
docker compose logs --tail=100 db dev
```

Suivi en continu des journaux PostgreSQL :

```sh
docker compose logs -f db
```

Pour arrêter le suivi, faites `Ctrl+C`. Pour arrêter les conteneurs tout en
gardant les données locales :

```sh
docker compose down
```

La base utilise `db/data/` comme stockage local. Les scripts SQL de
`db/init/` sont joués uniquement lors de l'initialisation d'une base vide. Ne
supprimez pas `db/data/` pour un dépannage ordinaire : cela effacerait les
données locales.

### Ajouter les tables du prototype à une base existante

Les scripts `db/init/003-boutique-schema.sql` et `db/init/004-boutique-seed.sql`
sont joués automatiquement sur une base neuve. Si votre base existe déjà, jouez-les
une seule fois, dans cet ordre et sans supprimer `db/data/` :

```sh
docker compose exec -T db psql -U app -d app -v ON_ERROR_STOP=1 < db/init/003-boutique-schema.sql
docker compose exec -T db psql -U app -d app -v ON_ERROR_STOP=1 < db/init/004-boutique-seed.sql
```

Un second passage échoue (les tables existent déjà) sans rien modifier. Pour
repartir de zéro, y compris vos questions de test, arrêtez les conteneurs,
supprimez `db/data/` puis relancez `docker compose up -d`.

Si le port hôte `5433` est déjà occupé, arrêtez l'autre service qui l'utilise
ou modifiez le port hôte dans `compose.yaml`. Conservez le port conteneur
`5432`; après modification, utilisez le nouveau port hôte pour les connexions
depuis votre machine.

## 9. Choix techniques, budget et périmètre

Les décisions sont justifiées dans des ADR (_Architecture Decision Records_),
dans [docs/adr/](docs/adr/) :

- [0001 : PostgreSQL 17](docs/adr/0001-postgresql.md)
- [0002 : fournisseur d'IA (API compatible OpenAI, Ollama local)](docs/adr/0002-fournisseur-ia.md)
- [0003 : Node.js et TypeScript](docs/adr/0003-stack-applicative.md)
- [0004 : budget à zéro euro](docs/adr/0004-budget-zero.md)
- [0005 : périmètre exclu](docs/adr/0005-perimetre-exclu.md)
- [0006 : dev container avec Docker Compose](docs/adr/0006-environnement-dev-container.md)
- [0007 : recommandation Givaudan dans l'API](docs/adr/0007-recommandation-givaudan.md) (proposée)
- [0008 : un seul modèle de langage, qwen2.5:3b](docs/adr/0008-modele-unique.md) (proposée)

En résumé : Node.js 24 et TypeScript pour l'API et le front, Express, Vite,
PostgreSQL 17 via Compose, et Ollama (`qwen2.5:3b`) en local, sans frais d'API.
Sont exclus : authentification, limitation de débit, RAG, déploiement de
production et tests fonctionnels automatisés.

Le service Python FastAPI/Ollama dans `ai/` est une expérimentation distincte :
il n'est pas lancé par Compose et n'est pas appelé par l'application web/API
principale, qui appelle directement l'API locale d'Ollama.

## 10. GitHub : équipes, rôles et protection des branches

### Équipes et rôles

| Équipe       | Rôle GitHub | Justification                                                                                                                           |
| ------------ | ----------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| `tech-leads` | Maintain    | Propriétaires de l'infrastructure (voir `.github/CODEOWNERS`); gèrent les réglages du dépôt sans être propriétaires de l'organisation.  |
| `product`    | Write       | Développent les fonctionnalités du produit; créent des branches et des pull requests, mais ne peuvent pas pousser sur `main`/`develop`. |
| `data`       | Write       | Travaillent sur la partie IA; même niveau que `product`, sans droits d'administration.                                                  |
| `evaluation` | Read        | Consultent le code, les pull requests et la CI pour évaluer le projet; aucun droit de modification.                                     |

Principe : droits minimaux nécessaires. Seuls les membres de `tech-leads`
approuvent les changements touchant `.devcontainer/`, `.github/`, `compose.yaml`,
`eslint.config.mjs` et `package.json` (revue obligatoire via `CODEOWNERS`).

### Protection de `main` et `develop`

Réglages à appliquer dans **Settings > Branches** (règle pour chaque branche) :

- Pull request obligatoire avant fusion; push direct refusé, y compris pour les
  administrateurs.
- Au moins une approbation; revue des propriétaires de code requise.
- Check de statut requis : **CI / qualite**, branche à jour avant fusion.

Démonstration : `git push origin develop` depuis un commit local doit être
refusé (`protected branch hook declined`).

### Exécution multi-machine

Pour le test multi-machine, répétez les étapes 1 à 5 sur deux machines ou
architectures distinctes, puis consignez le résultat dans le tableau suivant :

| Machine / OS | Architecture | `docker version` | API + PostgreSQL | Front | Appel IA |
| ------------ | ------------ | ---------------- | ---------------- | ----- | -------- |
|              |              |                  |                  |       |          |
|              |              |                  |                  |       |          |

Le dépôt ne contient pas de test automatisé multi-architecture.
