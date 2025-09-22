from telegram import InlineKeyboardButton, InlineKeyboardMarkup
import random
import logging
from consts import TITLE_MAX_LENGTH
import requests  # Aggiunto per la verifica degli URL delle immagini
import re
from io import BytesIO
from PIL import Image
from product_scorer import ProductScorer  # Sistema di scoring intelligente
from message_templates import MessageTemplates  # Template dinamici

# Configura il logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Inizializza i nuovi sistemi
product_scorer = ProductScorer()
message_templates = MessageTemplates()

def is_valid_image_url(url):
    """
    Verifica se un URL di immagine è valido (versione semplificata per compatibilità Amazon)

    Args:
        url: URL da verificare

    Returns:
        bool: True se l'URL sembra valido, False altrimenti
    """
    if not url or not isinstance(url, str) or not url.startswith("http"):
        logger.warning(f"URL non valido: {url}")
        return False

    # Verifica che contenga estensioni immagine comuni o domini Amazon
    if any(ext in url.lower() for ext in ['.jpg', '.jpeg', '.png', '.webp', '.gif']) or 'amazon' in url.lower():
        logger.info(f"URL immagine valido: {url[:50]}...")
        return True

    # Fallback: prova una richiesta HEAD più leggera
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8'
        }

        response = requests.head(url, headers=headers, timeout=5, allow_redirects=True)

        if response.status_code == 200:
            content_type = response.headers.get('content-type', '').lower()
            if 'image' in content_type:
                logger.info(f"URL immagine valido tramite HEAD: {url[:50]}...")
                return True

        logger.info(f"URL accettato per fallback: {url[:50]}...")
        return True  # Accetta comunque per evitare false negative

    except Exception as e:
        logger.info(f"Accetto URL per fallback: {url[:50]}...")
        return True  # Accetta comunque per evitare blocchi

def improve_title(original_title, max_length=70):
    """
    Migliora e ottimizza il titolo per renderlo più leggibile e attraente
    
    Args:
        original_title (str): Titolo originale
        max_length (int): Lunghezza massima del titolo
        
    Returns:
        str: Titolo migliorato
    """
    # Se il titolo è già abbastanza corto, verifichiamo solo se può essere migliorato
    if len(original_title) <= max_length:
        # Rimuovi frasi ridondanti comuni nei titoli Amazon
        title = original_title
        redundant_phrases = [
            "con spedizione Prime", "spedizione gratuita", "venduto da Amazon",
            "- Versione Italiana", "- Garanzia Italia", "in offerta", "in promozione",
            "spedizione veloce", "a prezzo scontato", "in sconto"
        ]
        for phrase in redundant_phrases:
            if phrase.lower() in title.lower():
                title = title.replace(phrase, "").replace(phrase.lower(), "")
        
        # Rimuovi caratteri non necessari
        title = title.replace("  ", " ").strip()
        return title
    
    # Per titoli più lunghi, facciamo una versione ottimizzata
    # Dividiamo il titolo in parti (marca, modello, specifiche)
    parts = original_title.split(" - ")
    
    # Se ci sono parti separate da " - ", prendiamo le prime due che sono in genere le più importanti
    if len(parts) > 1:
        title = " - ".join(parts[:2])
        # Se ancora troppo lungo, tronchiamo
        if len(title) > max_length:
            title = title[:max_length].rsplit(' ', 1)[0].strip()
    else:
        # Rimuoviamo alcune parole ridondanti comuni nei titoli Amazon
        title = original_title
        for word in ["con", "per", "da", "in", "e"]:
            title = title.replace(f" {word} ", " ")
        
        # Se ancora troppo lungo, tronchiamo
        if len(title) > max_length:
            title = title[:max_length].rsplit(' ', 1)[0].strip()
    
    # Assicuriamoci che il titolo non finisca con una preposizione o congiunzione
    for word in ["e", "a", "da", "in", "con", "su", "per", "tra", "fra"]:
        if title.lower().endswith(f" {word}"):
            title = title[:-len(word)-1].strip()
    
    # Aggiungiamo un punto alla fine se necessario
    if not any(title.endswith(c) for c in ['.', '!', '?']):
        title += "."
    
    return title

# This function allow us to create an HTML message to send
# You can edit all fields of message using HTML syntax
def create_item_html(items, min_discount_percent=1):
    """
    Crea messaggi HTML per i prodotti con sistema di scoring intelligente e template dinamici.

    Args:
        items: Lista di prodotti
        min_discount_percent: Percentuale minima di sconto per includere un prodotto (default: 1%)

    Returns:
        Lista di stringhe HTML e markup alternati
    """
    response = []
    logger.info(f'{5 * "*"} Creating enhanced posts with intelligent scoring {5 * "*"}')

    # PASSO 1: Preparazione dati base per tutti i prodotti
    prepared_items = []

    for item in items:
        # Verifica che l'item sia un dizionario
        if not isinstance(item, dict):
            logger.debug(f"Articolo scartato - formato non valido: {str(item)[:30]}...")
            continue

        # Verifica dati minimi necessari
        has_discount = ('savings' in item and 'original_price' in item and 'price' in item)

        if not has_discount:
            title = item.get('title', 'N/A') if isinstance(item, dict) else str(item)
            logger.debug(f"Articolo scartato - dati insufficienti: {title[:30]}...")
            continue

        try:
            # Migliora parsing prezzo - gestisce formati complessi come "42.00 (10.50 / l)"
            def clean_price(price_str):
                if not price_str:
                    return 0.0
                # Rimuovi simboli e prendi solo la prima parte numerica
                import re
                price_clean = re.sub(r'[^\d.,]', '', str(price_str).split('(')[0])
                price_clean = price_clean.replace(',', '.').strip()
                return float(price_clean) if price_clean else 0.0

            current_price = clean_price(item['price'])
            original_price = clean_price(item['original_price'])

            if original_price <= 0 or current_price >= original_price:
                title = item.get('title', 'N/A') if isinstance(item, dict) else str(item)
                logger.debug(f"Articolo scartato - prezzo non scontato: {title[:30]}...")
                continue

            discount_percent = ((original_price - current_price) / original_price) * 100
            item['discount_percent'] = int(round(discount_percent))

            # Verifica sconto minimo
            if discount_percent < min_discount_percent:
                logger.debug(f"Articolo scartato - sconto {discount_percent:.1f}% < {min_discount_percent}%")
                continue

            # Verifica immagine
            if 'image' in item and item['image'] and is_valid_image_url(item['image']):
                prepared_items.append(item)
                logger.debug(f"Prodotto preparato: {item.get('title', 'N/A')[:30]}...")
            else:
                logger.debug(f"Articolo scartato - immagine non valida")

        except Exception as e:
            logger.error(f"Errore preparazione prodotto: {str(e)}")
            continue

    logger.info(f"Prodotti preparati per scoring: {len(prepared_items)} su {len(items)} totali")

    if not prepared_items:
        logger.warning("Nessun prodotto valido per il scoring!")
        return []

    # PASSO 2: Applicazione sistema di scoring intelligente
    logger.info("🎯 Applicazione sistema di scoring intelligente...")
    top_products = product_scorer.get_top_products(prepared_items, limit=50)

    if not top_products:
        logger.warning("Nessun prodotto supera i criteri di qualità!")
        return []

    logger.info(f"✅ Selezionati {len(top_products)} prodotti di alta qualità")

    # PASSO 3: Creazione messaggi con template dinamici
    logger.info("🎨 Generazione messaggi con template dinamici...")

    for item in top_products:
        try:
            # Marca il prodotto come inviato per evitare duplicati futuri
            product_scorer.mark_as_sent(item)

            # Genera messaggio con template dinamico
            html = message_templates.create_message(item)

            # Crea bottone acquisto
            keyboard = [
                [InlineKeyboardButton("🛒 Acquista ora 🛒", callback_data='buy', url=item["url"])],
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)

            # Aggiungi messaggio e markup alla risposta
            response.append(html)
            response.append(reply_markup)

            score = item.get('quality_score', 0)
            logger.info(f"✅ Messaggio creato - Score: {score:.1f} - {item.get('title', 'N/A')[:40]}...")

        except Exception as e:
            logger.error(f"Errore nella creazione messaggio: {str(e)} - Prodotto: {item.get('title', 'N/A')[:30]}...")
            continue

    logger.info(f"🎉 Creati {len(response)//2} messaggi dinamici di alta qualità")

    # Log statistiche finali
    try:
        stats = product_scorer.get_statistics()
        logger.info(f"📊 Statistiche: {stats.get('total_products_sent', 0)} prodotti totali, "
                   f"media sconto {stats.get('average_discount', 0)}%")
    except Exception as e:
        logger.error(f"Errore nel recupero statistiche: {str(e)}")

    return response