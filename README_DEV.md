# README_DEV — Développement & opérations locales

Ce document décrit les commandes utiles pour développer et opérer le backend MarketPrice.

Prerequis
- Python 3.10+
- Installer dépendances:

```bash
python -m pip install -r requirements.txt
```

Configuration
- Copier `.env.sample` en `.env` et adapter si nécessaire.
- Un fichier `.env` d'exemple est fourni ; il contient `SECRET_KEY` et `DATABASE_URL`.

Initialisation DB

```bash
python scripts/init_data.py      # crée produits/marchés/admin
python scripts/seed_data.py      # (optionnel) peuple la BD pour dev
```

Migrations (Flask-Migrate)

```bash
# définir FLASK_APP=run.py
python -m flask db init          # (une seule fois)
python -m flask db migrate -m "msg"
python -m flask db upgrade
```

Backups / Restore

```bash
python scripts/backup_db.py      # crée backups/marketprice_YYYYMMDD_HHMMSS.db
python scripts/restore_db.py     # restaure le dernier backup
```

Scraper
- `scripts/run_scraper.py` exécute les scrapers enregistrés (inclut un scraper simulé).
- `scripts/schedule_scraper.py` démarre un scheduler local (APScheduler) pour exécuter périodiquement le scraper.

CI (GitHub Actions)
- Un workflow `ci.yml` est fourni pour exécuter tests automatiquement.

Tests

```bash
python -m pytest
```

Notes
- `scraper/web_scraper.py` contient un `GenericMarketScraper` configurable: on peut définir `row_selector` et `fields` pour extraire les données selon la structure du site.
- En production, configure `CACHE_TYPE` (Redis, Memcached) via `.env`.
