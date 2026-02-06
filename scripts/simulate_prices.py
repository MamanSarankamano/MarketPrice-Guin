"""
Script de simulation de collecte automatique des prix.

Objectif :
- Générer des prix simulés pour les produits et marchés déjà présents
  dans la base de données (créés par scripts/init_data.py).
- Enregistrer ces prix dans la base via SQLAlchemy.

Utilisation :
    # 1) Assure-toi que le venv est actif
    # 2) Initialise d'abord les données de base :
    #       python scripts/init_data.py
    # 3) Lance la simulation :
    #       python scripts/simulate_prices.py
"""

from pathlib import Path
import sys

# Assurer que le projet racine est dans le PYTHONPATH
ROOT_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT_DIR))

from app import create_app, db  # type: ignore
from scraper.web_scraper import PriceCollector, SimulatedPriceScraper  # type: ignore


def main():
    app = create_app()

    with app.app_context():
        collector = PriceCollector()

        # Configurer le scraper simulé :
        # - days_back: nombre de jours en arrière pour lesquels on génère des prix
        # - entries_per_day: nombre d'entrées par jour (aléatoirement réparties sur produits/marchés)
        simulated_scraper = SimulatedPriceScraper(
            days_back=7,
            entries_per_day=5,
            min_price=5000,
            max_price=250000,
        )

        collector.add_scraper(simulated_scraper)

        # Collecter les données simulées
        results = collector.collect_all()
        print(f"[SIMULATION] {len(results)} entrées de prix simulées générées.")

        if not results:
            print(
                "[SIMULATION] Aucune entrée générée. "
                "Vérifie que la base contient bien des produits et des marchés "
                "(lance scripts/init_data.py auparavant)."
            )
            return

        # Sauvegarde en base
        saved = collector.save_to_database(results, db.session)
        print(f"[SIMULATION] {saved} entrées de prix simulées enregistrées dans la base.")


if __name__ == "__main__":
    main()


