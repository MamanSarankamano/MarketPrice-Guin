"""
Module de scraping web pour collecter les prix des denrées alimentaires
depuis différentes sources en ligne
"""
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import random
import time
import logging
from typing import List, Dict, Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WebScraper:
    """Classe de base pour le scraping web"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def fetch_page(self, url: str, timeout: int = 10) -> Optional[BeautifulSoup]:
        """Récupérer une page web et la parser"""
        try:
            response = self.session.get(url, timeout=timeout)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'html.parser')
        except Exception as e:
            logger.error(f"Erreur lors de la récupération de {url}: {e}")
            return None
    
    def scrape(self) -> List[Dict]:
        """Méthode à surcharger dans les classes filles"""
        raise NotImplementedError("Cette méthode doit être implémentée dans les classes filles")


class GenericMarketScraper(WebScraper):
    """
    Scraper générique pour les sites de marchés locaux
    À adapter selon les sites disponibles en Guinée
    """
    
    def __init__(self, base_url: str):
        super().__init__()
        self.base_url = base_url
    
    def scrape(self) -> List[Dict]:
        """
        Scrape les prix depuis le site
        Retourne une liste de dictionnaires avec les données de prix
        Format: [{'produit': str, 'prix': float, 'marche': str, 'date': date, 'unite': str}]
        """
        results = []
        
        # Exemple de structure - à adapter selon les sites réels
        soup = self.fetch_page(self.base_url)
        if not soup:
            return results

        # Baseline implementation: chercher des lignes d'items via un sélecteur
        # Optionnellement, la sous-classe peut définir `row_selector` et `fields`
        row_selector = getattr(self, 'row_selector', None)
        fields = getattr(self, 'fields', None)

        if row_selector and fields:
            rows = soup.select(row_selector)
            for r in rows:
                try:
                    item = {}
                    for key, sel in fields.items():
                        el = r.select_one(sel)
                        item[key] = el.get_text(strip=True) if el else None

                    # Tentative de casting prix et date si présents
                    if item.get('prix'):
                        # Nettoyer les milliers/virgules
                        raw = item['prix'].replace('\xa0', '').replace(' ', '').replace(',', '.')
                        try:
                            item['prix'] = float(''.join(ch for ch in raw if (ch.isdigit() or ch == '.')))
                        except Exception:
                            item['prix'] = None

                    if item.get('date'):
                        item['date'] = item['date']  # Laisser tel quel; post-traiter si besoin

                    results.append(item)
                except Exception:
                    continue

        # Par défaut, retourner liste vide si pas de configuration
        return results


class AnnonceScraper(WebScraper):
    """
    Scraper pour les plateformes d'annonces locales guinéennes
    """
    
    def __init__(self):
        super().__init__()
        # URLs des plateformes d'annonces guinéennes
        self.annonce_urls = [
            # À remplir avec les vraies URLs
        ]
    
    def scrape(self) -> List[Dict]:
        """Scrape les prix depuis les plateformes d'annonces"""
        results = []
        
        for url in self.annonce_urls:
            soup = self.fetch_page(url)
            if soup:
                # TODO: Implémenter le parsing spécifique
                pass
        
        return results


class PriceCollector:
    """
    Classe principale pour orchestrer la collecte de prix
    depuis différentes sources
    """
    
    def __init__(self):
        self.scrapers = []
    
    def add_scraper(self, scraper: WebScraper):
        """Ajouter un scraper à la liste"""
        self.scrapers.append(scraper)
    
    def collect_all(self) -> List[Dict]:
        """Collecter les prix depuis toutes les sources"""
        all_results = []
        
        for scraper in self.scrapers:
            try:
                results = scraper.scrape()
                all_results.extend(results)
                # Pause entre les requêtes pour éviter la surcharge
                time.sleep(2)
            except Exception as e:
                logger.error(f"Erreur lors du scraping avec {scraper.__class__.__name__}: {e}")
        
        return all_results
    
    def save_to_database(self, results: List[Dict], db_session):
        """
        Sauvegarder les résultats dans la base de données
        Nécessite une session SQLAlchemy
        """
        from app.models import Produit, Marche, PriceEntry
        
        saved_count = 0
        
        for data in results:
            try:
                # Trouver ou créer le produit
                produit = Produit.query.filter_by(nom=data['produit']).first()
                if not produit:
                    produit = Produit(
                        nom=data['produit'],
                        categorie=data.get('categorie', 'autre'),
                        unite=data.get('unite', 'kg')
                    )
                    db_session.add(produit)
                    db_session.flush()
                
                # Trouver ou créer le marché
                marche = Marche.query.filter_by(nom=data['marche']).first()
                if not marche:
                    marche = Marche(
                        nom=data['marche'],
                        ville=data.get('ville', 'Inconnue'),
                        region=data.get('region', 'Inconnue'),
                        type_marche=data.get('type_marche', 'urbain')
                    )
                    db_session.add(marche)
                    db_session.flush()
                
                # Créer l'entrée de prix
                entry = PriceEntry(
                    produit_id=produit.id,
                    marche_id=marche.id,
                    prix=data['prix'],
                    date=data.get('date', datetime.now().date()),
                    source='scraper',
                    is_validated=False  # Nécessite validation manuelle
                )
                
                db_session.add(entry)
                saved_count += 1
                
            except Exception as e:
                logger.error(f"Erreur lors de la sauvegarde: {e}")
                continue
        
        db_session.commit()
        logger.info(f"{saved_count} entrées de prix sauvegardées")
        return saved_count


class SimulatedPriceScraper(WebScraper):
    """
    Scraper simulé qui génère des prix aléatoires pour les produits
    et marchés déjà existants dans la base de données.
    Utilisé pour alimenter la base sans dépendre de sources externes.
    """

    def __init__(
        self,
        min_price: int = 5000,
        max_price: int = 250000,
        days_back: int = 7,
        entries_per_day: int = 3,
    ):
        super().__init__()
        self.min_price = min_price
        self.max_price = max_price
        self.days_back = days_back
        self.entries_per_day = entries_per_day

    def scrape(self) -> List[Dict]:
        """
        Génère des entrées de prix simulées pour les derniers jours.
        Le format de sortie est compatible avec PriceCollector.save_to_database.
        """
        from app.models import Produit, Marche
        from app import db

        results: List[Dict] = []

        # Récupérer les produits et marchés existants
        produits = Produit.query.all()
        marches = Marche.query.all()

        if not produits or not marches:
            logger.warning(
                "SimulatedPriceScraper: aucun produit ou marché en base, "
                "lance d'abord scripts/init_data.py."
            )
            return results

        today = datetime.now().date()

        for day_offset in range(self.days_back):
            date = today - timedelta(days=day_offset)

            # Pour chaque jour, générer quelques entrées aléatoires
            for _ in range(self.entries_per_day):
                produit = random.choice(produits)
                marche = random.choice(marches)

                # Générer un prix dans une plage raisonnable, ajustée par catégorie
                base_min = self.min_price
                base_max = self.max_price

                if produit.categorie.lower().startswith("céréales") or produit.categorie.lower().startswith("cereal"):
                    base_min, base_max = 5000, 150000
                elif "huile" in produit.nom.lower():
                    base_min, base_max = 15000, 300000

                prix = random.randint(base_min, base_max)

                results.append(
                    {
                        "produit": produit.nom,
                        "prix": prix,
                        "marche": marche.nom,
                        "date": date,
                        "unite": produit.unite,
                        "categorie": produit.categorie,
                        "ville": marche.ville,
                        "region": marche.region,
                        "type_marche": marche.type_marche or "urbain",
                    }
                )

        logger.info(
            "SimulatedPriceScraper: %d entrées simulées générées sur %d jours",
            len(results),
            self.days_back,
        )

        return results


def run_scraping():
    """Fonction principale pour exécuter le scraping"""
    collector = PriceCollector()
    
    # Ajouter les scrapers disponibles
    # collector.add_scraper(GenericMarketScraper("https://example.com/market"))
    # collector.add_scraper(AnnonceScraper())
    
    # Collecter les données
    results = collector.collect_all()
    
    return results

