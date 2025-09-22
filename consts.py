# NOTA: Questo file è mantenuto per compatibilità
# La configurazione principale è ora in config.py

from config import (
    TELEGRAM_BOT_TOKEN as TOKEN,
    TELEGRAM_CHANNEL as CHANNEL_NAME,
    AMAZON_ACCESS_KEY as ACCESS_KEY,
    AMAZON_SECRET_KEY as SECRET_KEY,
    AMAZON_PARTNER_TAG as PARTNER_TAG,
    MIN_HOUR,
    MAX_HOUR,
    PAUSE_MINUTES,
    MESSAGES_PER_BATCH,
    MIN_DISCOUNT_PERCENT
)

# Impostazioni Amazon aggiuntive (mantenute per compatibilità)
AMAZON_HOST = "webservices.amazon.it"
AMAZON_REGION = "eu-west-1"
COUNTRY_CODE = "IT"

# Impostazioni legacy
TITLE_MAX_LENGTH = 70

# Impostazioni immagini legacy (ora in config.py)
IMAGE_FONT_PATH = "comicbd.ttf"
IMAGE_FONT_SIZE = 32
IMAGE_DISCOUNT_FONT_SIZE = 40
IMAGE_PRICE_FONT_SIZE = 36
IMAGE_ORIGINAL_PRICE_FONT_SIZE = 28
IMAGE_DISCOUNT_COLOR = "#FF0000"
IMAGE_PRICE_COLOR = "#008000"
IMAGE_ORIGINAL_PRICE_COLOR = "#666666"
IMAGE_BACKGROUND_COLOR = "#FFFFFF"