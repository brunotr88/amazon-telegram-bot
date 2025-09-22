from typing import Dict, List
import telegram
from telegram import ParseMode
from telegram.error import BadRequest
from amazon_api import search_items
from create_messages import create_item_html
import time
from datetime import datetime
import random
from consts import *
import requests
from io import BytesIO
from image_processor import ImageProcessor
import re
from PIL import Image
import logging

# Sistema di logging avanzato
from logger_setup import setup_advanced_logging, log_api_call, log_message_sent

# Inizializza logging avanzato
logger_system = setup_advanced_logging()
logger = logging.getLogger(__name__)

# ********** Author: Samir Salman **********
# ********** Modified to improve image handling **********


# Definizione delle categorie e parole chiave
categories = {
    "Automotive": [
        "Yamaha YZF-R1",
        "Kawasaki Ninja ZX-10R",
        "Honda CBR1000RR Fireblade",
        "Ducati Panigale (1199 / 1299 / V4)",
        "BMW S 1000 RR",
        "Suzuki GSX-R1000",
        "Aprilia RSV4",
        "MV Agusta F4",
        "Yamaha YZF-R6",
        "Honda CBR600RR",
        "Casco integrale AGV Pista GP RR",
        "Tuta in pelle Alpinestars GP Tech",
        "Impianto frenante Brembo racing moto",
        "Pneumatici Pirelli Diablo Supercorsa",
        "Centralina Rapid Bike Evo moto",
        "Pedane arretrate Lightech racing moto",
        "Frizione antisaltellamento STM moto",
        "Scarichi Akrapovic racing moto",
        "Tubi freno in treccia Goodridge racing",
        "Guanti racing Dainese Full Metal",
        "Pedane arretrate CNC Racing",
        "Carene in vetroresina Speed Fiber",
        "Kit tubazioni freno aeronautiche Hel",
        "Protezione leva freno Rizoma",
        "Scarico completo Arrow racing",
        "Semimanubri regolabili Renthal",
        "Quickshifter Translogic",
        "Raccordo decatalizzatore SC-Project",
        "Cupolino racing Puig",
        "Centralina aggiuntiva Bazzaz",
        "Action cam GoPro per moto",
        "Manometro digitale da pista",
        "Coperture termiche (tyre warmers) racing",
        "Cavalletti alzamoto anteriore e posteriore",
        "Paraschiena Alpinestars track",
        "Visiera a strappo (tear-off) per casco racing",
        "Olio motore Motul 300V competizione",
        "Protezione serbatoio in carbonio",
        "Guanti meccanico professionali pit",
        "Borsa da sella monoposto"
    ]
}

# Inizializza il processore di immagini con le impostazioni predefinite
image_processor = ImageProcessor(
    font_path=IMAGE_FONT_PATH if 'IMAGE_FONT_PATH' in globals() else 'Arial.ttf',
    font_size=IMAGE_FONT_SIZE if 'IMAGE_FONT_SIZE' in globals() else 24,
    discount_font_size=IMAGE_DISCOUNT_FONT_SIZE if 'IMAGE_DISCOUNT_FONT_SIZE' in globals() else None,
    price_font_size=IMAGE_PRICE_FONT_SIZE if 'IMAGE_PRICE_FONT_SIZE' in globals() else None,
    original_price_font_size=IMAGE_ORIGINAL_PRICE_FONT_SIZE if 'IMAGE_ORIGINAL_PRICE_FONT_SIZE' in globals() else None,
    discount_color=IMAGE_DISCOUNT_COLOR if 'IMAGE_DISCOUNT_COLOR' in globals() else '#FF0000',
    price_color=IMAGE_PRICE_COLOR if 'IMAGE_PRICE_COLOR' in globals() else '#008000',
    original_price_color=IMAGE_ORIGINAL_PRICE_COLOR if 'IMAGE_ORIGINAL_PRICE_COLOR' in globals() else '#666666',
    bg_color=IMAGE_BACKGROUND_COLOR if 'IMAGE_BACKGROUND_COLOR' in globals() else '#FFFFFF'
)


def is_active() -> bool:
    """Verifica se il bot dovrebbe essere attivo in questo momento"""
    now = datetime.now().time()
    return MIN_HOUR < now.hour < MAX_HOUR


def is_valid_image_url(url):
    """
    Verifica se un URL di immagine è valido e accessibile, controllando effettivamente 
    che restituisca dati di immagine validi.
    
    Args:
        url: URL da verificare
        
    Returns:
        bool: True se l'URL è valido e restituisce un'immagine, False altrimenti
    """
    if not url or not isinstance(url, str) or not url.startswith("http"):
        logger.warning(f"URL non valido: {url}")
        return False
        
    try:
        # Tenta di scaricare l'immagine per verificare che sia realmente valida
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8'
        }
        
        response = requests.get(
            url,
            headers=headers,
            timeout=10,
            stream=True,
            allow_redirects=True
        )
        
        if response.status_code == 200:
            try:
                # Verifica che il contenuto sia effettivamente un'immagine
                img_data = BytesIO(response.content)
                img = Image.open(img_data)
                # Verifica che l'immagine sia valida
                img.verify()
                logger.info(f"URL immagine valido e contiene un'immagine valida: {url[:50]}...")
                return True
            except Exception as e:
                logger.error(f"URL restituisce dati non validi come immagine: {str(e)}")
                return False
        else:
            logger.warning(f"URL non accessibile, status code: {response.status_code}")
            return False
    except requests.exceptions.Timeout:
        logger.warning(f"Timeout durante la verifica dell'URL: {url}")
        return False
    except Exception as e:
        logger.error(f"Errore nella verifica dell'URL immagine {url}: {str(e)}")
        return False


def download_image(image_url):
    """
    Scarica un'immagine da un URL
    
    Args:
        image_url: URL dell'immagine da scaricare
        
    Returns:
        BytesIO contenente l'immagine o None se il download fallisce
    """
    if not image_url:
        logger.error("URL immagine mancante")
        return None
        
    # Verifica preliminare che l'URL sia una stringa valida
    if not isinstance(image_url, str) or not image_url.startswith("http"):
        logger.error(f"URL immagine non valido: {image_url}")
        return None
        
    try:
        # Aggiunge gestione dei timeout e altri parametri
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8'
        }
        
        response = requests.get(
            image_url,
            headers=headers,
            timeout=20,
            stream=True,
            allow_redirects=True
        )
        
        if response.status_code == 200:
            try:
                # Verifica che il contenuto sia effettivamente un'immagine
                img_data = BytesIO(response.content)
                
                # Verifica che sia un'immagine valida
                try:
                    img = Image.open(img_data)
                    img.verify()  # Verifica che l'immagine sia valida
                    img_data.seek(0)  # Resetta il puntatore del BytesIO
                except Exception as e:
                    logger.error(f"Dati scaricati non sono un'immagine valida: {str(e)}")
                    return None
                
                img_size = len(response.content)
                logger.info(f"Immagine scaricata con successo: {img_size} bytes")
                return img_data
            except Exception as e:
                logger.error(f"Errore nell'elaborazione dei dati dell'immagine: {str(e)}")
                return None
        else:
            logger.warning(f"Impossibile scaricare l'immagine. Codice: {response.status_code}, URL: {image_url[:50]}...")
            return None
    except requests.exceptions.Timeout:
        logger.error(f"Timeout durante il download dell'immagine: {image_url[:50]}...")
        return None
    except requests.exceptions.TooManyRedirects:
        logger.error(f"Troppi redirect durante il download dell'immagine: {image_url[:50]}...")
        return None
    except requests.exceptions.RequestException as e:
        logger.error(f"Errore nella richiesta durante il download dell'immagine: {str(e)}")
        return None
    except Exception as e:
        logger.error(f"Errore generico durante il download dell'immagine: {str(e)}")
        return None


def send_message(bot: telegram.Bot, message_text: str, reply_markup=None) -> bool:
    """
    Invia un singolo messaggio al canale Telegram
    
    Args:
        bot: Istanza del bot Telegram
        message_text: Testo del messaggio da inviare
        reply_markup: Markup della risposta (opzionale)
        
    Returns:
        bool: True se l'invio è riuscito, False altrimenti
    """
    try:
        # Verifica se il messaggio contiene un tag immagine
        image_url = None
        
        # Usa regex per estrarre l'URL dell'immagine
        try:
            pattern = r"<a href='(https?://[^']+)'>&#8205</a>"
            match = re.search(pattern, message_text)
            if match:
                image_url = match.group(1)
                logger.info(f"URL immagine estratto con regex: {image_url[:50]}...")
                
                # Rimuove il tag immagine dal messaggio
                message_text = message_text.replace(f"<a href='{image_url}'>&#8205</a>\n", "")
        except Exception as e:
            logger.error(f"Errore nell'estrazione URL immagine con regex: {str(e)}")
        
        # Se non abbiamo un'immagine valida, non inviamo il messaggio
        if not image_url:
            logger.warning("Nessuna immagine trovata nel messaggio, il messaggio non verrà inviato")
            return False
            
        # Verifichiamo ulteriormente che l'URL dell'immagine sia ancora valido
        if not is_valid_image_url(image_url):
            logger.warning(f"URL immagine non valido o inaccessibile: {image_url[:50]}...")
            return False
            
        # Estrai informazioni sui prezzi e sconti dal messaggio
        current_price = None
        original_price = None
        discount_percent = None
        savings_value = None
        
        logger.info("Elaborazione messaggio per estrazione prezzi")
        
        # Cerca il "Non più" value - questo è il vero prezzo originale
        non_piu_start = message_text.find("Non più: ") + 9
        if non_piu_start > 9:  # Se trovato
            non_piu_end = message_text.find("€", non_piu_start)
            if non_piu_end > 0:
                original_price = message_text[non_piu_start:non_piu_end].strip() + "€"
                logger.info(f"Prezzo originale estratto da 'Non più': {original_price}")
        
        # Cerca "Ora a soli" - questo è il prezzo corrente nel nuovo formato
        ora_a_soli_start = message_text.find("Ora a soli: ") + 12
        if ora_a_soli_start > 12:  # Se trovato
            ora_a_soli_end = message_text.find("€", ora_a_soli_start)
            if ora_a_soli_end > 0:
                current_price = message_text[ora_a_soli_start:ora_a_soli_end].strip() + "€"
                logger.info(f"Prezzo corrente estratto da 'Ora a soli': {current_price}")
        
        # Cerca "SCONTO DEL" - questo è il valore percentuale dello sconto nel nuovo formato
        discount_pattern = r"SCONTO DEL (\d+)%"
        discount_match = re.search(discount_pattern, message_text)
        if discount_match:
            discount_percent = int(discount_match.group(1))
            logger.info(f"Percentuale di sconto estratta da 'SCONTO DEL': {discount_percent}%")
        
        # Cerca "Risparmi ben" - questo è il risparmio effettivo nel nuovo formato
        risparmi_start = message_text.find("Risparmi ben ") + 13
        if risparmi_start > 13:  # Se trovato
            risparmi_end = message_text.find("€", risparmi_start)
            if risparmi_end > 0:
                savings_value = message_text[risparmi_start:risparmi_end].strip() + "€"
                logger.info(f"Risparmio estratto da 'Risparmi ben': {savings_value}")
        
        if not discount_percent:
            # Cerca anche nel vecchio formato per lo sconto
            discount_pattern = r"Sconto: (\d+)%"
            discount_match = re.search(discount_pattern, message_text)
            if discount_match:
                discount_percent = int(discount_match.group(1))
                logger.info(f"Percentuale di sconto estratta da 'Sconto': {discount_percent}%")
        
        if not savings_value:
            # Cerca il risparmio in vecchi formati
            savings_patterns = [
                r"✅ <b>Risparmi: ([0-9,.]+)€</b>",
                r"Risparmi: ([0-9,.]+)"
            ]
            for pattern in savings_patterns:
                savings_match = re.search(pattern, message_text)
                if savings_match:
                    savings_value = savings_match.group(1) + "€"
                    logger.info(f"Risparmio estratto con pattern: {savings_value}")
                    break
        
        # Verifica di coerenza dei prezzi
        if current_price and original_price and savings_value:
            try:
                current_float = float(current_price.replace('€', '').replace(',', '.').strip())
                original_float = float(original_price.replace('€', '').replace(',', '.').strip())
                savings_float = float(savings_value.replace('€', '').replace(',', '.').strip())
                
                # Verifica che original - current = savings (con una piccola tolleranza per errori di arrotondamento)
                calculated_savings = original_float - current_float
                if abs(calculated_savings - savings_float) > 0.02:
                    logger.warning(f"Incongruenza nei prezzi: originale {original_float} - corrente {current_float} = " +
                                 f"{calculated_savings}, ma il risparmio dichiarato è {savings_float}")
                    # Usiamo sempre il risparmio dichiarato per determinare il prezzo originale corretto
                    corrected_original = current_float + savings_float
                    original_price = f"{corrected_original:.2f}€".replace('.', ',')
                    logger.info(f"Prezzo originale corretto: {original_price}")
            except Exception as e:
                logger.error(f"Errore nella verifica di coerenza dei prezzi: {str(e)}")
        
        # Calcola la percentuale di sconto se abbiamo sia il prezzo attuale che originale ma manca lo sconto
        if current_price and original_price and not discount_percent:
            try:
                discount_percent = image_processor.calculate_discount_percentage(
                    current_price, original_price)
                logger.info(f"Percentuale di sconto calcolata: {discount_percent}%")
            except Exception as e:
                logger.error(f"Errore nel calcolo dello sconto: {str(e)}")
        
        # Log riepilogativo dei valori trovati
        logger.info(f"Riepilogo prezzi - Attuale: {current_price}, Originale: {original_price}, Sconto: {discount_percent}%, Risparmio: {savings_value}")
        
        # STRATEGIA 1: Prima tenta di inviare l'immagine elaborata con informazioni di prezzo
        try:
            # Elabora l'immagine
            processed_image = image_processor.process_image(
                image_url=image_url,
                discount=discount_percent,
                current_price=current_price,
                original_price=original_price
            )
            
            if processed_image:
                try:
                    log_api_call("send_photo", {"chat_id": CHANNEL_NAME, "processed": True})
                    bot.send_photo(
                        chat_id=CHANNEL_NAME,
                        photo=processed_image,
                        caption=message_text,
                        reply_markup=reply_markup,
                        parse_mode=ParseMode.HTML
                    )
                    log_message_sent({"tipo": "foto_elaborata", "canale": CHANNEL_NAME})
                    logger.info("✅ Inviato messaggio con foto elaborata")
                    return True
                except Exception as e:
                    logger.error(f"Errore nell'invio della foto elaborata: {str(e)}")
                    # Continua con la prossima strategia
            else:
                logger.warning("Impossibile elaborare l'immagine, tentativo con immagine originale")
        except Exception as e:
            logger.error(f"Errore durante l'elaborazione dell'immagine: {str(e)}")
        
        # STRATEGIA 2: Se non è stato possibile elaborare l'immagine, prova a scaricare e inviare l'originale
        try:
            image_data = download_image(image_url)
            if image_data:
                try:
                    bot.send_photo(
                        chat_id=CHANNEL_NAME,
                        photo=image_data,
                        caption=message_text,
                        reply_markup=reply_markup,
                        parse_mode=ParseMode.HTML
                    )
                    logger.info("Inviato messaggio con foto originale")
                    return True
                except Exception as e:
                    logger.error(f"Errore nell'invio della foto originale: {str(e)}")
                    # Continua con la prossima strategia
            else:
                logger.warning(f"Impossibile scaricare l'immagine da {image_url}")
        except Exception as e:
            logger.error(f"Errore durante il download dell'immagine: {str(e)}")
        
        # STRATEGIA 3: Se non è stato possibile scaricare l'immagine, prova a inviarla direttamente tramite URL
        try:
            bot.send_photo(
                chat_id=CHANNEL_NAME,
                photo=image_url,
                caption=message_text,
                reply_markup=reply_markup,
                parse_mode=ParseMode.HTML
            )
            logger.info("Inviato messaggio con URL dell'immagine")
            return True
        except Exception as e:
            logger.error(f"Errore nell'invio dell'URL dell'immagine: {str(e)}")
            # Non inviamo messaggi senza immagini
            return False
            
    except BadRequest as e:
        logger.error(f"Errore nella richiesta: {str(e)}")
        return False
    except Exception as e:
        logger.error(f"Errore nell'invio del messaggio: {str(e)}")
        return False


def send_message_batch(bot: telegram.Bot, message_list: List, batch_size: int = 2) -> List:
    """
    Invia un batch di messaggi al canale Telegram, saltando quelli che non possono essere inviati
    
    Args:
        bot: Istanza del bot Telegram
        message_list: Lista di stringhe di messaggio e markup alternati
        batch_size: Numero di messaggi da inviare nel batch (default: 2)
        
    Returns:
        List: Lista dei messaggi rimanenti dopo l'invio del batch
    """
    messages_sent = 0
    indices_to_remove = []
    
    # Assicuriamoci che batch_size sia un numero pari
    # perché ogni elemento occupa 2 posizioni nella lista (testo e markup)
    batch_size = min(batch_size, len(message_list) // 2)
    
    # Calcola quanti elementi dalla lista dobbiamo elaborare
    items_to_process = batch_size * 2
    
    # Invia i messaggi del batch
    for i in range(0, items_to_process, 2):
        if i+1 < len(message_list):  # Verifica che ci sia anche il markup
            # Prova a inviare il messaggio
            success = send_message(bot, message_list[i], message_list[i+1])
            
            # Anche se il messaggio non viene inviato (success = False), lo rimuoviamo comunque
            # perché significa che ha un problema con l'immagine e non vogliamo riprovare
            indices_to_remove.extend([i, i+1])
            
            if success:
                messages_sent += 1
                logger.info("Messaggio inviato con successo")
            else:
                logger.warning("Messaggio saltato a causa di problemi con l'immagine")
            
            # Piccola pausa tra i messaggi per evitare limitazioni API
            time.sleep(1)
    
    logger.info(f"Inviati {messages_sent} messaggi su {batch_size} richiesti")
    
    # Rimuovi gli elementi inviati o saltati dalla lista
    remaining_messages = [msg for idx, msg in enumerate(message_list) if idx not in indices_to_remove]
    return remaining_messages


# Funzione principale del bot
def run_bot(bot: telegram.Bot, categories: Dict[str, List[str]]) -> None:
    """Funzione principale che esegue il bot"""
    logger.info(f"Bot avviato - Configurato per inviare {MESSAGES_PER_BATCH} messaggi ogni {PAUSE_MINUTES} minuti")
    logger.info("Modalità rigorosa: i messaggi senza immagini valide verranno scartati")
    
    # Ciclo principale
    while True:
        try:
            items_full = []
            # Iteriamo attraverso le parole chiave
            for category in categories:
                for keyword in categories[category]:
                    logger.info(f"Ricerca per categoria '{category}' e keyword '{keyword}'")
                    # Iteriamo attraverso le pagine
                    for page in range(1, 3):  # Limitiamo a 2 pagine per evitare troppo utilizzo dell'API
                        items = search_items(keyword, category, item_page=page)
                        # Limite di tempo per le richieste API di Amazon è 1 secondo
                        time.sleep(1)
                        if items:
                            logger.info(f"Trovati {len(items)} prodotti per {keyword} (pagina {page})")
                            items_full.extend(items)

            logger.info(f'Richieste completate: trovati {len(items_full)} prodotti')

            # Mescoliamo i risultati
            random.shuffle(items_full)

            # Creiamo i messaggi HTML - ora filtrerà rigorosamente per immagini valide
            res = create_item_html(items_full, MIN_DISCOUNT_PERCENT if 'MIN_DISCOUNT_PERCENT' in globals() else 1)
            logger.info(f"Creati {len(res)//2} messaggi da inviare con immagini verificate")
            
            if not res:
                logger.warning("Nessun prodotto con sconto e immagine valida trovato. Aspetto prima di riprovare.")
                time.sleep(60 * 30)  # Attendi 30 minuti prima di rifare la ricerca
                continue

            # Finché abbiamo elementi nella nostra lista
            while len(res) > 1:  # Serve almeno un elemento per inviare un messaggio
                # Se il bot è attivo
                if is_active():
                    try:
                        # Invio batch di messaggi - ora salterà automaticamente i messaggi problematici
                        logger.info(f'Invio batch di {min(MESSAGES_PER_BATCH, len(res)//2)} messaggi al canale {CHANNEL_NAME}')
                        res = send_message_batch(bot, res, MESSAGES_PER_BATCH)
                    except Exception as e:
                        logger.error(f"Errore nell'invio del batch di messaggi: {str(e)}")
                        # In caso di errore grave, saltiamo metà dei messaggi rimanenti
                        half_len = len(res) // 2
                        res = res[half_len:] if half_len > 0 else []
                        continue

                    # Pausa tra i batch di messaggi
                    if res:  # Se ci sono ancora messaggi da inviare
                        logger.info(f"In pausa per {PAUSE_MINUTES} minuti prima del prossimo batch")
                        time.sleep(60 * PAUSE_MINUTES)
                else:
                    # Se il bot non è attivo
                    logger.info(
                        f'Bot inattivo, attivo solo tra le ore {MIN_HOUR} e {MAX_HOUR}'
                    )
                    # Controllo ogni 5 minuti se il bot dovrebbe essere attivo
                    time.sleep(60 * 5)

        except Exception as e:
            logger.error(f"Eccezione nel ciclo principale: {str(e)}")
            # Attendi 10 minuti in caso di errore per evitare di sovraccaricare le API
            time.sleep(60 * 10)


if __name__ == "__main__":
    try:
        # Log informazioni di avvio
        config_info = {
            'CHANNEL_NAME': CHANNEL_NAME,
            'MIN_HOUR': MIN_HOUR,
            'MAX_HOUR': MAX_HOUR,
            'PAUSE_MINUTES': PAUSE_MINUTES,
            'MESSAGES_PER_BATCH': MESSAGES_PER_BATCH,
            'MIN_DISCOUNT_PERCENT': MIN_DISCOUNT_PERCENT,
            'TOKEN_CONFIGURED': bool(TOKEN and TOKEN != "your_bot_token_here")
        }

        logger_system.log_bot_startup(config_info)

        # Crea l'istanza del bot
        logger.info("🤖 Creazione istanza bot Telegram...")
        bot = telegram.Bot(token=TOKEN)

        # Test connessione
        logger.info("🔗 Test connessione bot...")
        me = bot.get_me()
        logger.info(f"✅ Bot connesso: @{me.username} ({me.first_name})")

        # Test accesso canale
        logger.info(f"📢 Test accesso canale {CHANNEL_NAME}...")
        chat = bot.get_chat(CHANNEL_NAME)
        logger.info(f"✅ Canale accessibile: {chat.title}")

        logger.info("🚀 Avvio ciclo principale del bot...")

        # Esecuzione del bot
        run_bot(bot=bot, categories=categories)

    except KeyboardInterrupt:
        logger.info("🛑 Bot terminato manualmente dall'utente")
    except Exception as e:
        logger.error(f"💥 Errore critico durante l'avvio: {str(e)}")
        logger_system.log_error_context(e, {
            'fase': 'avvio_bot',
            'token_presente': bool(TOKEN),
            'canale': CHANNEL_NAME
        })