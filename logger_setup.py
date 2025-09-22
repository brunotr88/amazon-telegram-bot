"""
Sistema di logging avanzato con rotazione giornaliera e compressione automatica
Permette di tracciare tutti gli errori e le operazioni del bot
"""

import logging
import logging.handlers
import os
from datetime import datetime, timedelta
import gzip
import shutil
from pathlib import Path

class AdvancedLogger:
    def __init__(self, log_dir="logs", max_days=7, max_file_size_mb=10):
        """
        Inizializza il sistema di logging avanzato

        Args:
            log_dir (str): Directory per i file di log
            max_days (int): Numero massimo di giorni di log da mantenere
            max_file_size_mb (int): Dimensione massima file log in MB
        """
        self.log_dir = Path(log_dir)
        self.max_days = max_days
        self.max_file_size_bytes = max_file_size_mb * 1024 * 1024

        # Crea directory se non esiste
        self.log_dir.mkdir(exist_ok=True)

        # Setup logging
        self.setup_logging()

        # Pulizia log vecchi
        self.cleanup_old_logs()

    def setup_logging(self):
        """Configura il sistema di logging"""

        # Data corrente per nome file
        today = datetime.now().strftime("%Y-%m-%d")

        # File di log principali
        main_log_file = self.log_dir / f"bot_{today}.log"
        error_log_file = self.log_dir / f"errors_{today}.log"
        debug_log_file = self.log_dir / f"debug_{today}.log"

        # Formatter personalizzato
        detailed_formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(name)-20s | %(funcName)-15s:%(lineno)-4d | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )

        simple_formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(message)s',
            datefmt='%H:%M:%S'
        )

        # Root logger
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.DEBUG)

        # Rimuovi handler esistenti per evitare duplicati
        for handler in root_logger.handlers[:]:
            root_logger.removeHandler(handler)

        # Handler per console (solo INFO e superiori)
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(simple_formatter)
        root_logger.addHandler(console_handler)

        # Handler per file principale (INFO e superiori)
        main_handler = logging.handlers.RotatingFileHandler(
            main_log_file,
            maxBytes=self.max_file_size_bytes,
            backupCount=5,
            encoding='utf-8'
        )
        main_handler.setLevel(logging.INFO)
        main_handler.setFormatter(detailed_formatter)
        root_logger.addHandler(main_handler)

        # Handler per errori (WARNING e superiori)
        error_handler = logging.handlers.RotatingFileHandler(
            error_log_file,
            maxBytes=self.max_file_size_bytes,
            backupCount=3,
            encoding='utf-8'
        )
        error_handler.setLevel(logging.WARNING)
        error_handler.setFormatter(detailed_formatter)
        root_logger.addHandler(error_handler)

        # Handler per debug (DEBUG e superiori) - solo se richiesto
        if os.environ.get('BOT_DEBUG', '').lower() in ('true', '1', 'yes'):
            debug_handler = logging.handlers.RotatingFileHandler(
                debug_log_file,
                maxBytes=self.max_file_size_bytes,
                backupCount=2,
                encoding='utf-8'
            )
            debug_handler.setLevel(logging.DEBUG)
            debug_handler.setFormatter(detailed_formatter)
            root_logger.addHandler(debug_handler)

        # Log di startup
        logger = logging.getLogger(__name__)
        logger.info("="*80)
        logger.info("SISTEMA DI LOGGING AVANZATO INIZIALIZZATO")
        logger.info(f"Directory log: {self.log_dir.absolute()}")
        logger.info(f"File principale: {main_log_file.name}")
        logger.info(f"File errori: {error_log_file.name}")
        logger.info(f"Rotazione file dopo: {self.max_file_size_bytes/1024/1024:.1f} MB")
        logger.info(f"Conservazione log: {self.max_days} giorni")
        if os.environ.get('BOT_DEBUG'):
            logger.info(f"File debug: {debug_log_file.name}")
            logger.info("MODALITA DEBUG ATTIVA")
        logger.info("="*80)

    def cleanup_old_logs(self):
        """Rimuove e comprime log vecchi"""
        try:
            cutoff_date = datetime.now() - timedelta(days=self.max_days)

            for log_file in self.log_dir.glob("*.log*"):
                # Estrai data dal nome file
                try:
                    if "_" in log_file.stem:
                        date_str = log_file.stem.split("_")[1]
                        if len(date_str) == 10:  # YYYY-MM-DD
                            file_date = datetime.strptime(date_str, "%Y-%m-%d")

                            if file_date < cutoff_date:
                                # Comprimi prima di eliminare se non è già compresso
                                if not log_file.suffix == '.gz':
                                    self.compress_log_file(log_file)
                                else:
                                    # Elimina file compressi troppo vecchi
                                    log_file.unlink()
                                    logging.info(f"Log vecchio eliminato: {log_file.name}")
                except (ValueError, IndexError):
                    # Nome file non standard, salta
                    continue

        except Exception as e:
            logging.error(f"Errore nella pulizia log: {e}")

    def compress_log_file(self, log_file):
        """Comprimi un file di log"""
        try:
            compressed_file = log_file.with_suffix(log_file.suffix + '.gz')

            with open(log_file, 'rb') as f_in:
                with gzip.open(compressed_file, 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)

            # Rimuovi file originale
            log_file.unlink()
            logging.info(f"Log compresso: {log_file.name} -> {compressed_file.name}")

        except Exception as e:
            logging.error(f"Errore nella compressione di {log_file}: {e}")

    def log_system_info(self):
        """Logga informazioni di sistema per debugging"""
        logger = logging.getLogger(__name__)

        try:
            import sys
            import platform

            logger.info("-" * 50)
            logger.info("INFORMAZIONI SISTEMA")
            logger.info(f"Python: {sys.version}")
            logger.info(f"Piattaforma: {platform.platform()}")
            logger.info(f"Architettura: {platform.architecture()}")
            logger.info(f"Directory lavoro: {os.getcwd()}")

            # Informazioni moduli importanti
            try:
                import telegram
                logger.info(f"python-telegram-bot: {telegram.__version__}")
            except ImportError as e:
                logger.error(f"Errore import telegram: {e}")

            try:
                import requests
                logger.info(f"requests: {requests.__version__}")
            except ImportError as e:
                logger.error(f"Errore import requests: {e}")

            try:
                import PIL
                logger.info(f"Pillow: {PIL.__version__}")
            except ImportError as e:
                logger.error(f"Errore import PIL: {e}")

            logger.info("-" * 50)

        except Exception as e:
            logger.error(f"Errore nel log informazioni sistema: {e}")

    def log_bot_startup(self, config_info=None):
        """Logga informazioni di avvio del bot"""
        logger = logging.getLogger(__name__)

        logger.info("🤖 AVVIO BOT TELEGRAM")
        logger.info(f"Timestamp: {datetime.now().isoformat()}")

        if config_info:
            logger.info("CONFIGURAZIONE:")
            for key, value in config_info.items():
                # Nasconde informazioni sensibili
                if any(sensitive in key.lower() for sensitive in ['token', 'key', 'secret', 'password']):
                    value = '*' * len(str(value)) if value else 'NON CONFIGURATO'
                logger.info(f"  {key}: {value}")

        self.log_system_info()

    def log_error_context(self, error, context_info=None):
        """Logga un errore con contesto dettagliato"""
        logger = logging.getLogger(__name__)

        logger.error("=" * 60)
        logger.error("ERRORE CRITICO RILEVATO")
        logger.error(f"Errore: {type(error).__name__}: {error}")

        if context_info:
            logger.error("CONTESTO:")
            for key, value in context_info.items():
                logger.error(f"  {key}: {value}")

        # Stack trace
        import traceback
        logger.error("STACK TRACE:")
        logger.error(traceback.format_exc())
        logger.error("=" * 60)

    def get_recent_errors(self, hours=24):
        """Restituisce errori recenti per debugging"""
        try:
            cutoff_time = datetime.now() - timedelta(hours=hours)
            today = datetime.now().strftime("%Y-%m-%d")
            error_file = self.log_dir / f"errors_{today}.log"

            if not error_file.exists():
                return []

            recent_errors = []
            with open(error_file, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        # Estrai timestamp dalla linea
                        timestamp_str = line.split(' | ')[0]
                        timestamp = datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S')

                        if timestamp >= cutoff_time:
                            recent_errors.append(line.strip())
                    except (ValueError, IndexError):
                        continue

            return recent_errors

        except Exception as e:
            logging.error(f"Errore nel recupero errori recenti: {e}")
            return []

# Inizializza il sistema di logging globale
def setup_advanced_logging():
    """Inizializza il sistema di logging avanzato"""
    return AdvancedLogger()

# Funzioni helper per logging strutturato
def log_api_call(api_name, params=None, response_info=None):
    """Logga chiamata API"""
    logger = logging.getLogger('api_calls')

    log_msg = f"API: {api_name}"
    if params:
        # Nasconde parametri sensibili
        safe_params = {}
        for k, v in params.items():
            if any(sensitive in k.lower() for sensitive in ['token', 'key', 'secret']):
                safe_params[k] = '[HIDDEN]'
            else:
                safe_params[k] = v
        log_msg += f" | Params: {safe_params}"

    if response_info:
        log_msg += f" | Response: {response_info}"

    logger.info(log_msg)

def log_message_sent(message_info):
    """Logga messaggio inviato"""
    logger = logging.getLogger('messages')
    logger.info(f"Messaggio inviato: {message_info}")

def log_product_processed(product_info):
    """Logga prodotto processato"""
    logger = logging.getLogger('products')
    logger.info(f"Prodotto processato: {product_info}")