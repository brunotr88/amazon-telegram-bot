"""
Sistema di scoring intelligente per la selezione dei prodotti Amazon
Analizza e classifica i prodotti in base a criteri multipli per migliorare la qualità delle offerte
"""

import re
import sqlite3
import logging
import hashlib
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import os

logger = logging.getLogger(__name__)

class ProductScorer:
    def __init__(self, db_path="products_database.db"):
        """
        Inizializza il sistema di scoring dei prodotti

        Args:
            db_path (str): Percorso del database SQLite per tracking duplicati
        """
        self.db_path = db_path
        self.init_database()

        # Pesi per il calcolo del punteggio (totale = 100)
        self.scoring_weights = {
            'discount_weight': 30,        # Peso dello sconto percentuale
            'price_range_weight': 20,     # Fascia di prezzo ottimale
            'category_match_weight': 25,  # Match con categorie target moto
            'title_quality_weight': 15,   # Qualità e chiarezza del titolo
            'image_quality_weight': 10    # Presenza e qualità immagine
        }

        # Categorie target con pesi specifici per moto/racing
        self.target_categories = {
            # Categorie principali moto (peso alto)
            'moto_primary': {
                'keywords': ['moto', 'motocicletta', 'motorcycle', 'bike', 'superbike', 'racing'],
                'weight': 1.0
            },
            # Accessori moto specifici
            'moto_accessories': {
                'keywords': ['casco', 'helmet', 'tuta', 'guanti', 'stivali', 'protezioni', 'ginocchiere'],
                'weight': 0.9
            },
            # Parti meccaniche
            'moto_parts': {
                'keywords': ['scarico', 'freno', 'frizione', 'pneumatico', 'catena', 'corona', 'pignone'],
                'weight': 0.95
            },
            # Elettronica moto
            'moto_electronics': {
                'keywords': ['centralina', 'quickshifter', 'actioncam', 'navigatore', 'interfono'],
                'weight': 0.85
            },
            # Tuning e performance
            'moto_tuning': {
                'keywords': ['racing', 'performance', 'sport', 'track', 'pista', 'competition'],
                'weight': 0.9
            }
        }

        # Parole chiave da evitare (prodotti di bassa qualità)
        self.blacklist_keywords = [
            'cinese', 'chinese', 'replica', 'fake', 'imitazione', 'copia',
            'economico', 'low cost', 'plastica', 'giocattolo', 'bambini',
            'usato', 'used', 'ricondizionato', 'broken', 'difettoso'
        ]

        # Fasce di prezzo ottimali per categoria
        self.optimal_price_ranges = {
            'moto_primary': (500, 5000),      # Moto complete
            'moto_accessories': (30, 800),     # Caschi, tute, guanti
            'moto_parts': (20, 1500),         # Parti meccaniche
            'moto_electronics': (50, 2000),   # Elettronica
            'moto_tuning': (40, 1200)         # Accessori tuning
        }

    def init_database(self):
        """Inizializza il database SQLite per tracking dei prodotti"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Tabella per tracking prodotti già inviati
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sent_products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id TEXT UNIQUE NOT NULL,
                    asin TEXT,
                    title_hash TEXT,
                    price REAL,
                    discount_percent INTEGER,
                    sent_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    click_count INTEGER DEFAULT 0,
                    last_clicked TIMESTAMP
                )
            ''')

            # Tabella per tracking performance template
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS template_performance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    template_type TEXT NOT NULL,
                    clicks INTEGER DEFAULT 0,
                    views INTEGER DEFAULT 0,
                    conversion_rate REAL DEFAULT 0.0,
                    last_used TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            conn.commit()
            conn.close()
            logger.info("Database inizializzato con successo")

        except Exception as e:
            logger.error(f"Errore nell'inizializzazione del database: {str(e)}")

    def calculate_product_score(self, product: Dict) -> Tuple[float, Dict]:
        """
        Calcola il punteggio complessivo di un prodotto

        Args:
            product (Dict): Dizionario con i dati del prodotto

        Returns:
            Tuple[float, Dict]: Punteggio (0-100) e dettagli del calcolo
        """
        scores = {}

        # 1. Punteggio sconto (0-30 punti)
        discount_score = self._score_discount(product)
        scores['discount'] = discount_score

        # 2. Punteggio fascia di prezzo (0-20 punti)
        price_score = self._score_price_range(product)
        scores['price_range'] = price_score

        # 3. Punteggio categoria (0-25 punti)
        category_score = self._score_category_match(product)
        scores['category'] = category_score

        # 4. Punteggio qualità titolo (0-15 punti)
        title_score = self._score_title_quality(product)
        scores['title'] = title_score

        # 5. Punteggio immagine (0-10 punti)
        image_score = self._score_image_quality(product)
        scores['image'] = image_score

        # Calcola punteggio totale
        total_score = sum(scores.values())

        # Penalità per parole blacklist
        blacklist_penalty = self._check_blacklist(product)
        total_score -= blacklist_penalty
        scores['blacklist_penalty'] = blacklist_penalty

        # Assicura che il punteggio sia tra 0 e 100
        total_score = max(0, min(100, total_score))

        logger.debug(f"Prodotto: {product.get('title', 'N/A')[:30]}... - Score: {total_score:.1f}")

        return total_score, scores

    def _score_discount(self, product: Dict) -> float:
        """Calcola punteggio basato sulla percentuale di sconto"""
        if 'discount_percent' not in product:
            return 0.0

        discount = product['discount_percent']

        # Curva di scoring ottimizzata
        if discount < 10:
            return 0.0  # Sconto troppo basso
        elif discount < 20:
            return (discount - 10) * 1.5  # 0-15 punti
        elif discount <= 50:
            return 15 + (discount - 20) * 0.5  # 15-30 punti
        elif discount <= 70:
            return 30 - (discount - 50) * 0.3  # 30-24 punti (plateau)
        else:
            return 20.0  # Sconto troppo alto, sospetto

    def _score_price_range(self, product: Dict) -> float:
        """Calcola punteggio basato sulla fascia di prezzo ottimale"""
        if 'price' not in product:
            return 0.0

        try:
            price = float(product['price'].replace('€', '').replace(',', '.').strip())
        except:
            return 0.0

        # Determina categoria prodotto per fascia prezzo
        category = self._determine_product_category(product)
        price_range = self.optimal_price_ranges.get(category, (20, 1000))

        min_price, max_price = price_range

        if price < min_price * 0.5:
            return 5.0  # Troppo economico, qualità dubbia
        elif price < min_price:
            return 10.0  # Economico ma accettabile
        elif price <= max_price:
            return 20.0  # Fascia ottimale
        elif price <= max_price * 1.5:
            return 15.0  # Caro ma accettabile
        else:
            return 8.0   # Troppo caro

    def _score_category_match(self, product: Dict) -> float:
        """Calcola punteggio basato sul match con categorie target"""
        title = product.get('title', '').lower()
        category = product.get('category', '').lower()
        description = product.get('description', '').lower()

        text_to_analyze = f"{title} {category} {description}"

        max_score = 0.0

        for cat_name, cat_data in self.target_categories.items():
            keywords = cat_data['keywords']
            weight = cat_data['weight']

            # Conta match delle keyword
            matches = sum(1 for keyword in keywords if keyword in text_to_analyze)

            if matches > 0:
                # Calcola punteggio per questa categoria
                match_score = min(25, matches * 8) * weight
                max_score = max(max_score, match_score)

        return max_score

    def _score_title_quality(self, product: Dict) -> float:
        """Calcola punteggio basato sulla qualità del titolo"""
        title = product.get('title', '')

        if not title:
            return 0.0

        score = 0.0

        # Lunghezza ottimale (non troppo corto, non troppo lungo)
        length = len(title)
        if 30 <= length <= 100:
            score += 5.0
        elif 20 <= length <= 150:
            score += 3.0
        else:
            score += 1.0

        # Presenza di informazioni tecniche
        tech_indicators = ['mm', 'kg', 'lt', 'cc', 'hp', 'cv', 'w', 'v', 'a']
        if any(indicator in title.lower() for indicator in tech_indicators):
            score += 3.0

        # Presenza di marche famose
        famous_brands = ['yamaha', 'honda', 'ducati', 'kawasaki', 'bmw', 'suzuki', 'aprilia',
                        'agv', 'shoei', 'arai', 'alpinestars', 'dainese', 'akrapovic', 'brembo']
        if any(brand in title.lower() for brand in famous_brands):
            score += 4.0

        # Penalità per caratteri spam
        spam_chars = title.count('!') + title.count('???') + title.count('***')
        score -= min(spam_chars * 0.5, 3.0)

        # Presenza di modello/codice
        if re.search(r'[A-Z0-9]{3,}', title):
            score += 3.0

        return min(15.0, max(0.0, score))

    def _score_image_quality(self, product: Dict) -> float:
        """Calcola punteggio basato sulla presenza e qualità dell'immagine"""
        if 'image' not in product or not product['image']:
            return 0.0

        score = 8.0  # Base score per presenza immagine

        image_url = product['image']

        # Controlla se è un'immagine Amazon ufficiale
        if 'images-amazon.com' in image_url:
            score += 2.0

        # Controlla risoluzione dall'URL
        if any(size in image_url for size in ['large', 'L', '500', '400']):
            score += 0.0  # Già incluso nel base score
        elif any(size in image_url for size in ['medium', 'M', '300']):
            score -= 1.0
        elif any(size in image_url for size in ['small', 'S', '200']):
            score -= 2.0

        return min(10.0, max(0.0, score))

    def _check_blacklist(self, product: Dict) -> float:
        """Controlla presenza di parole blacklist e applica penalità"""
        title = product.get('title', '').lower()
        description = product.get('description', '').lower()

        text_to_check = f"{title} {description}"

        penalty = 0.0
        for blackword in self.blacklist_keywords:
            if blackword in text_to_check:
                penalty += 15.0  # Penalità pesante

        return min(penalty, 50.0)  # Max 50 punti di penalità

    def _determine_product_category(self, product: Dict) -> str:
        """Determina la categoria principale del prodotto per ottimizzazioni"""
        title = product.get('title', '').lower()
        category = product.get('category', '').lower()

        text = f"{title} {category}"

        # Controlla ogni categoria in ordine di specificità
        for cat_name, cat_data in self.target_categories.items():
            keywords = cat_data['keywords']
            if any(keyword in text for keyword in keywords):
                return cat_name

        return 'moto_accessories'  # Default

    def is_duplicate(self, product: Dict, days_threshold: int = 7) -> bool:
        """
        Controlla se un prodotto è già stato inviato di recente

        Args:
            product (Dict): Prodotto da controllare
            days_threshold (int): Giorni entro cui considerare duplicato

        Returns:
            bool: True se è un duplicato recente
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Crea hash del titolo per identificazione
            title = product.get('title', '')
            title_hash = hashlib.md5(title.encode()).hexdigest()

            # Controlla se esiste nei giorni recenti
            threshold_date = datetime.now() - timedelta(days=days_threshold)

            cursor.execute('''
                SELECT COUNT(*) FROM sent_products
                WHERE (asin = ? OR title_hash = ?)
                AND sent_date > ?
            ''', (product.get('id', ''), title_hash, threshold_date))

            count = cursor.fetchone()[0]
            conn.close()

            return count > 0

        except Exception as e:
            logger.error(f"Errore nel controllo duplicati: {str(e)}")
            return False

    def mark_as_sent(self, product: Dict):
        """Marca un prodotto come inviato nel database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            title = product.get('title', '')
            title_hash = hashlib.md5(title.encode()).hexdigest()

            price = 0.0
            if 'price' in product:
                try:
                    price = float(product['price'].replace('€', '').replace(',', '.').strip())
                except:
                    pass

            cursor.execute('''
                INSERT OR REPLACE INTO sent_products
                (product_id, asin, title_hash, price, discount_percent)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                product.get('id', ''),
                product.get('id', ''),
                title_hash,
                price,
                product.get('discount_percent', 0)
            ))

            conn.commit()
            conn.close()

        except Exception as e:
            logger.error(f"Errore nel salvataggio prodotto inviato: {str(e)}")

    def get_top_products(self, products: List[Dict], limit: int = 20) -> List[Dict]:
        """
        Seleziona i migliori prodotti basandosi sul punteggio

        Args:
            products (List[Dict]): Lista prodotti da valutare
            limit (int): Numero massimo di prodotti da restituire

        Returns:
            List[Dict]: Lista prodotti ordinati per punteggio
        """
        scored_products = []

        for product in products:
            # Salta duplicati recenti
            if self.is_duplicate(product):
                logger.info(f"Prodotto duplicato saltato: {product.get('title', 'N/A')[:30]}...")
                continue

            # Calcola punteggio
            score, score_details = self.calculate_product_score(product)

            if score >= 25.0:  # Soglia minima di qualità molto rilassata
                product['quality_score'] = score
                product['score_details'] = score_details
                scored_products.append(product)

                logger.info(f"Prodotto qualificato - Score: {score:.1f} - {product.get('title', 'N/A')[:40]}...")
            else:
                logger.debug(f"Prodotto scartato - Score basso: {score:.1f} - {product.get('title', 'N/A')[:30]}...")

        # Ordina per punteggio decrescente
        scored_products.sort(key=lambda x: x['quality_score'], reverse=True)

        # Restituisce i migliori
        top_products = scored_products[:limit]

        logger.info(f"Selezionati {len(top_products)} prodotti di qualità su {len(products)} totali")

        return top_products

    def get_statistics(self) -> Dict:
        """Restituisce statistiche sui prodotti e performance"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Statistiche prodotti inviati
            cursor.execute('SELECT COUNT(*) FROM sent_products')
            total_sent = cursor.fetchone()[0]

            cursor.execute('SELECT COUNT(*) FROM sent_products WHERE sent_date > datetime("now", "-7 days")')
            sent_week = cursor.fetchone()[0]

            cursor.execute('SELECT AVG(discount_percent) FROM sent_products')
            avg_discount = cursor.fetchone()[0] or 0

            cursor.execute('SELECT AVG(price) FROM sent_products')
            avg_price = cursor.fetchone()[0] or 0

            conn.close()

            return {
                'total_products_sent': total_sent,
                'products_sent_this_week': sent_week,
                'average_discount': round(avg_discount, 1),
                'average_price': round(avg_price, 2)
            }

        except Exception as e:
            logger.error(f"Errore nel recupero statistiche: {str(e)}")
            return {}