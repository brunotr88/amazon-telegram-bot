#!/usr/bin/env python3
"""
Parser semplificato per risposte Amazon PA-API 5.0
Estrae informazioni prodotti dal response JSON
"""

def parse_response(response):
    """
    Estrae i dati essenziali dalla risposta Amazon PA-API

    Args:
        response: Risposta API Amazon

    Returns:
        list: Lista di prodotti con informazioni essenziali
    """
    products = []

    try:
        if not hasattr(response, 'search_result') or not response.search_result:
            return products

        if not hasattr(response.search_result, 'items') or not response.search_result.items:
            return products

        for item in response.search_result.items:
            try:
                product = {}

                # ASIN (ID prodotto)
                if hasattr(item, 'asin'):
                    product['id'] = item.asin

                # Titolo
                if hasattr(item, 'item_info') and hasattr(item.item_info, 'title'):
                    if hasattr(item.item_info.title, 'display_value'):
                        product['title'] = item.item_info.title.display_value

                # URL prodotto
                if hasattr(item, 'detail_page_url'):
                    product['url'] = item.detail_page_url

                # Immagine principale
                if hasattr(item, 'images') and hasattr(item.images, 'primary'):
                    if hasattr(item.images.primary, 'large'):
                        if hasattr(item.images.primary.large, 'url'):
                            product['image'] = item.images.primary.large.url
                    elif hasattr(item.images.primary, 'medium'):
                        if hasattr(item.images.primary.medium, 'url'):
                            product['image'] = item.images.primary.medium.url

                # Prezzi
                price_info = {}
                if hasattr(item, 'offers') and hasattr(item.offers, 'listings'):
                    if item.offers.listings and len(item.offers.listings) > 0:
                        listing = item.offers.listings[0]

                        # Prezzo corrente
                        if hasattr(listing, 'price') and hasattr(listing.price, 'display_amount'):
                            price_info['current'] = listing.price.display_amount

                        # Prezzo originale (se disponibile)
                        if hasattr(listing, 'saving_basis') and hasattr(listing.saving_basis, 'display_amount'):
                            price_info['original'] = listing.saving_basis.display_amount

                        # Risparmio
                        if hasattr(listing, 'price') and hasattr(listing, 'saving_basis'):
                            if hasattr(listing.price, 'amount') and hasattr(listing.saving_basis, 'amount'):
                                try:
                                    current_amount = float(listing.price.amount)
                                    original_amount = float(listing.saving_basis.amount)
                                    if original_amount > current_amount:
                                        savings = original_amount - current_amount
                                        discount_percent = int((savings / original_amount) * 100)
                                        price_info['savings'] = f"{savings:.2f}"
                                        price_info['discount_percent'] = discount_percent
                                except (ValueError, ZeroDivisionError):
                                    pass

                # Aggiungi prezzi al prodotto
                if 'current' in price_info:
                    product['price'] = price_info['current']
                if 'original' in price_info:
                    product['original_price'] = price_info['original']
                if 'savings' in price_info:
                    product['savings'] = price_info['savings']
                if 'discount_percent' in price_info:
                    product['discount_percent'] = price_info['discount_percent']

                # Descrizione breve (se disponibile)
                if hasattr(item, 'item_info'):
                    features = []
                    if hasattr(item.item_info, 'features'):
                        if hasattr(item.item_info.features, 'display_values'):
                            features = item.item_info.features.display_values[:3]  # Prime 3 feature

                    if features:
                        product['description'] = " • ".join(features)

                # Aggiungi solo prodotti con informazioni minime essenziali
                if 'id' in product and 'title' in product and 'url' in product:
                    products.append(product)

            except Exception as e:
                # Salta prodotti con errori di parsing
                continue

    except Exception as e:
        # Log errore ma non bloccare
        pass

    return products

def extract_price_number(price_string):
    """
    Estrae il numero dal prezzo formattato

    Args:
        price_string (str): Prezzo formattato (es. "€ 29,99")

    Returns:
        float: Valore numerico del prezzo
    """
    if not price_string:
        return 0.0

    try:
        # Rimuovi simboli e spazi
        clean_price = price_string.replace('€', '').replace('$', '').replace(' ', '').replace(',', '.')
        return float(clean_price)
    except (ValueError, AttributeError):
        return 0.0

def calculate_discount_percent(current_price, original_price):
    """
    Calcola la percentuale di sconto

    Args:
        current_price (str): Prezzo corrente
        original_price (str): Prezzo originale

    Returns:
        int: Percentuale di sconto
    """
    try:
        current = extract_price_number(current_price)
        original = extract_price_number(original_price)

        if original > current > 0:
            discount = ((original - current) / original) * 100
            return int(round(discount))
    except:
        pass

    return 0