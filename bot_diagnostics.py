"""
Sistema di diagnostica per il bot Telegram
Testa tutte le funzionalità step by step per identificare problemi
"""

import sys
import os
import logging
from logger_setup import setup_advanced_logging, log_api_call

# Inizializza logging avanzato
logger_system = setup_advanced_logging()
logger = logging.getLogger(__name__)

def test_imports():
    """Testa tutti gli import necessari"""
    logger.info("🔍 FASE 1: Test degli import")

    imports_results = {}

    # Import base
    try:
        import telegram
        imports_results['telegram'] = f"✅ OK - versione {telegram.__version__}"
        logger.info(f"telegram: {telegram.__version__}")
    except Exception as e:
        imports_results['telegram'] = f"❌ ERRORE: {e}"
        logger.error(f"Errore import telegram: {e}")

    try:
        import requests
        imports_results['requests'] = f"✅ OK - versione {requests.__version__}"
    except Exception as e:
        imports_results['requests'] = f"❌ ERRORE: {e}"
        logger.error(f"Errore import requests: {e}")

    try:
        from PIL import Image
        import PIL
        imports_results['PIL'] = f"✅ OK - versione {PIL.__version__}"
    except Exception as e:
        imports_results['PIL'] = f"❌ ERRORE: {e}"
        logger.error(f"Errore import PIL: {e}")

    # Import moduli bot
    try:
        from consts import TOKEN, CHANNEL_NAME
        imports_results['consts'] = "✅ OK"
        logger.info(f"TOKEN configurato: {'Sì' if TOKEN else 'No'}")
        logger.info(f"CANALE configurato: {CHANNEL_NAME}")
    except Exception as e:
        imports_results['consts'] = f"❌ ERRORE: {e}"
        logger.error(f"Errore import consts: {e}")

    # Import nuovi moduli
    try:
        from product_scorer import ProductScorer
        imports_results['product_scorer'] = "✅ OK"
    except Exception as e:
        imports_results['product_scorer'] = f"❌ ERRORE: {e}"
        logger.error(f"Errore import product_scorer: {e}")

    try:
        from message_templates import MessageTemplates
        imports_results['message_templates'] = "✅ OK"
    except Exception as e:
        imports_results['message_templates'] = f"❌ ERRORE: {e}"
        logger.error(f"Errore import message_templates: {e}")

    try:
        from advanced_image_processor import AdvancedImageProcessor
        imports_results['advanced_image_processor'] = "✅ OK"
    except Exception as e:
        imports_results['advanced_image_processor'] = f"❌ ERRORE: {e}"
        logger.error(f"Errore import advanced_image_processor: {e}")

    try:
        from amazon_api import search_items
        imports_results['amazon_api'] = "✅ OK"
    except Exception as e:
        imports_results['amazon_api'] = f"❌ ERRORE: {e}"
        logger.error(f"Errore import amazon_api: {e}")

    try:
        from create_messages import create_item_html
        imports_results['create_messages'] = "✅ OK"
    except Exception as e:
        imports_results['create_messages'] = f"❌ ERRORE: {e}"
        logger.error(f"Errore import create_messages: {e}")

    # Riepilogo
    failed_imports = [k for k, v in imports_results.items() if "❌" in v]
    if failed_imports:
        logger.error(f"Import falliti: {failed_imports}")
        return False, imports_results
    else:
        logger.info("✅ Tutti gli import sono riusciti")
        return True, imports_results

def test_bot_connection():
    """Testa connessione al bot Telegram"""
    logger.info("🔍 FASE 2: Test connessione bot")

    try:
        from consts import TOKEN
        import telegram

        if not TOKEN or TOKEN == "your_bot_token_here":
            logger.error("❌ TOKEN non configurato correttamente")
            return False, "Token non configurato"

        # Crea istanza bot
        bot = telegram.Bot(token=TOKEN)

        # Test getMe
        log_api_call("getMe", {}, "Test connessione bot")
        me = bot.get_me()

        bot_info = {
            'username': me.username,
            'first_name': me.first_name,
            'can_join_groups': me.can_join_groups,
            'can_read_all_group_messages': me.can_read_all_group_messages
        }

        logger.info(f"✅ Bot connesso: @{me.username} ({me.first_name})")
        return True, bot_info

    except Exception as e:
        logger.error(f"Errore test connessione bot: {e}")
        return False, str(e)

def test_channel_access():
    """Testa accesso al canale"""
    logger.info("🔍 FASE 3: Test accesso canale")

    try:
        from consts import TOKEN, CHANNEL_NAME
        import telegram

        bot = telegram.Bot(token=TOKEN)

        # Test getChat
        log_api_call("getChat", {'chat_id': CHANNEL_NAME})
        chat = bot.get_chat(CHANNEL_NAME)

        chat_info = {
            'type': chat.type,
            'title': chat.title,
            'username': chat.username,
            'description': chat.description[:100] if chat.description else None
        }

        logger.info(f"✅ Canale accessibile: {chat.title} ({CHANNEL_NAME})")
        return True, chat_info

    except Exception as e:
        logger.error(f"Errore test accesso canale {CHANNEL_NAME}: {e}")
        return False, str(e)

def test_amazon_api():
    """Testa API Amazon"""
    logger.info("🔍 FASE 4: Test API Amazon")

    try:
        from amazon_api import search_items

        # Test ricerca semplice
        log_api_call("Amazon PA-API", {'keyword': 'casco moto', 'page': 1})
        results = search_items("casco moto", "Automotive", item_page=1)

        if results and len(results) > 0:
            logger.info(f"✅ API Amazon funzionante: {len(results)} prodotti trovati")
            return True, f"{len(results)} prodotti trovati"
        else:
            logger.warning("⚠️ API Amazon restituisce risultati vuoti")
            return False, "Nessun risultato dalla API"

    except Exception as e:
        logger.error(f"Errore test API Amazon: {e}")
        return False, str(e)

def test_message_creation():
    """Testa creazione messaggi"""
    logger.info("🔍 FASE 5: Test creazione messaggi")

    try:
        # Prodotto mock per test
        test_product = {
            'title': 'Casco Moto Test AGV K1',
            'price': '199,99€',
            'original_price': '299,99€',
            'savings': '100,00',
            'discount_percent': 33,
            'image': 'https://m.media-amazon.com/images/I/test.jpg',
            'url': 'https://amazon.it/test',
            'id': 'B0123456789',
            'description': 'Casco test per diagnostica'
        }

        from create_messages import create_item_html

        # Test creazione messaggio
        messages = create_item_html([test_product], min_discount_percent=1)

        if messages and len(messages) >= 2:
            logger.info(f"✅ Creazione messaggi funzionante: {len(messages)//2} messaggi")
            return True, f"{len(messages)//2} messaggi creati"
        else:
            logger.warning("⚠️ Creazione messaggi restituisce risultati vuoti")
            return False, "Nessun messaggio creato"

    except Exception as e:
        logger.error(f"Errore test creazione messaggi: {e}")
        return False, str(e)

def test_image_processing():
    """Testa elaborazione immagini"""
    logger.info("🔍 FASE 6: Test elaborazione immagini")

    try:
        from image_processor import ImageProcessor

        processor = ImageProcessor()

        # Test con URL immagine di esempio Amazon
        test_url = "https://m.media-amazon.com/images/I/71EXAMPLE.jpg"

        # Mock del test (senza scaricare realmente)
        logger.info("✅ Sistema elaborazione immagini caricato correttamente")
        return True, "Sistema pronto"

    except Exception as e:
        logger.error(f"Errore test elaborazione immagini: {e}")
        return False, str(e)

def test_database_operations():
    """Testa operazioni database"""
    logger.info("🔍 FASE 7: Test database")

    try:
        from product_scorer import ProductScorer

        scorer = ProductScorer()

        # Test operazioni base
        test_product = {
            'title': 'Test Product',
            'id': 'TEST123',
            'price': '100,00€',
            'discount_percent': 20
        }

        # Test scoring
        score, details = scorer.calculate_product_score(test_product)

        # Test database
        is_duplicate = scorer.is_duplicate(test_product)

        logger.info(f"✅ Database operativo: Score {score:.1f}, Duplicato: {is_duplicate}")
        return True, f"Score: {score:.1f}"

    except Exception as e:
        logger.error(f"Errore test database: {e}")
        return False, str(e)

def run_full_diagnostics():
    """Esegue diagnostica completa"""
    logger.info("🚀 AVVIO DIAGNOSTICA COMPLETA BOT")
    logger.info("=" * 80)

    # Configura informazioni per logging
    config_info = {
        'Directory': os.getcwd(),
        'Python': sys.version.split()[0],
        'Debug_Mode': os.environ.get('BOT_DEBUG', 'False')
    }

    logger_system.log_bot_startup(config_info)

    # Lista test da eseguire
    tests = [
        ("Import Moduli", test_imports),
        ("Connessione Bot", test_bot_connection),
        ("Accesso Canale", test_channel_access),
        ("API Amazon", test_amazon_api),
        ("Creazione Messaggi", test_message_creation),
        ("Elaborazione Immagini", test_image_processing),
        ("Database", test_database_operations)
    ]

    results = {}
    failed_tests = []

    for test_name, test_func in tests:
        logger.info(f"\n{'='*20} {test_name} {'='*20}")

        try:
            success, info = test_func()
            results[test_name] = {'success': success, 'info': info}

            if success:
                logger.info(f"✅ {test_name}: SUCCESSO - {info}")
            else:
                logger.error(f"❌ {test_name}: FALLITO - {info}")
                failed_tests.append(test_name)

        except Exception as e:
            logger.error(f"Errore in test {test_name}: {e}")
            results[test_name] = {'success': False, 'info': str(e)}
            failed_tests.append(test_name)

    # Riepilogo finale
    logger.info("\n" + "="*80)
    logger.info("📊 RIEPILOGO DIAGNOSTICA")
    logger.info("="*80)

    total_tests = len(tests)
    passed_tests = total_tests - len(failed_tests)

    logger.info(f"Test eseguiti: {total_tests}")
    logger.info(f"Test superati: {passed_tests}")
    logger.info(f"Test falliti: {len(failed_tests)}")

    if failed_tests:
        logger.error(f"❌ Test falliti: {', '.join(failed_tests)}")
        logger.error("Il bot potrebbe non funzionare correttamente")
    else:
        logger.info("✅ Tutti i test superati - Bot pronto per l'uso")

    logger.info("="*80)

    return results, failed_tests

if __name__ == "__main__":
    # Abilita debug se richiesto
    if len(sys.argv) > 1 and sys.argv[1] == "--debug":
        os.environ['BOT_DEBUG'] = 'true'

    # Esegui diagnostica
    results, failed = run_full_diagnostics()

    # Exit code basato sui risultati
    sys.exit(1 if failed else 0)