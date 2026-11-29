# LaMaliceCode — Portfolio Clean Code & Clean Architecture

> Un portfolio minimaliste, accessible et conçu comme une démonstration concrète de Clean Architecture, SOLID et TDD.

## Ce que montre ce projet

Le site personnel de **Benjamin Gornadha ([@LaMaliceCode](https://www.youtube.com/@LaMaliceCode))** — centré sur le **Clean Code**, **SOLID**, **SRP**, la **Clean Architecture**, le **TDD** et le code maintenable.

## Architecture (Clean Architecture — Dependency Rule stricte)

Les dépendances pointent **exclusivement vers l'intérieur** (`presentation` & `infrastructure` → `application` → `domain`), règle vérifiée automatiquement par un test AST (`tests/test_architecture.py`) :

```
├── domain/                  # Cœur métier pur (Value Objects immuables, invariants, 0 dépendance externe)
├── application/             # Cas d'usage (GetPortfolioView, RefreshChannelSnapshot) & Ports (Protocol)
├── infrastructure/
│   ├── content/             # Contenu statique typé (PortfolioContentPort)
│   ├── persistence/         # Cache JSON atomique (ChannelCachePort)
│   ├── system/              # Horloge & scheduler quotidien (ClockPort, APScheduler)
│   └── youtube/             # Passerelle API YouTube batchée sans N+1 (VideoCatalogPort)
├── presentation/
│   ├── theme/               # Palette centralisée, CSS custom properties & garde prefers-reduced-motion
│   ├── ui/                  # Primitives réutilisables & HTML sémantique accessible
│   ├── sections/            # Sections stateless pilotées par des modèles typés
│   └── pages/               # Orchestration de la page d'accueil
├── tests/                   # Suite TDD par couche + garde AST de la Dependency Rule
├── bootstrap.py             # Composition Root unique (assemblage & injection de dépendances)
└── main.py                  # Point d'entrée minimal
```

## Installation & Lancement local

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
```

Crée un fichier `.env` à la racine (non committé) :

```env
YOUTUBE_API_KEY=ta_cle_api
YOUTUBE_CHANNEL_ID=ton_channel_id
```

Lancer le serveur :

```bash
python main.py
```

Accessible sur [http://localhost:8080](http://localhost:8080).

## Lancer les tests

```bash
pytest
```

## Déploiement

Déployé sur **Scalingo** via `Procfile` (`web: python main.py`) sur [https://www.lamalicecode.fr](https://www.lamalicecode.fr).
