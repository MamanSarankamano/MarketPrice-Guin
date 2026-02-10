"""Script simple pour exécuter le scraper et sauvegarder les résultats en base."""
from app import create_app, db
from scraper.web_scraper import PriceCollector, SimulatedPriceScraper


def run_once():
    app = create_app()
    with app.app_context():
        collector = PriceCollector()
        # Ajouter un scraper simulé si aucun scraper réel n'est configuré
        collector.add_scraper(SimulatedPriceScraper())
        results = collector.collect_all()
        saved = collector.save_to_database(results, db.session)
        print(f"Scraper: {saved} entrées sauvegardées")


if __name__ == '__main__':
    run_once()
