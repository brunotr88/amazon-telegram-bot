#!/usr/bin/env python3
"""
Script per configurare rapidamente un nuovo canale
Copia la directory del bot e personalizza la configurazione
"""

import os
import shutil
import json
from pathlib import Path

def setup_new_channel():
    """Wizard interattivo per configurare un nuovo canale"""

    print("🚀 SETUP NUOVO CANALE TELEGRAM BOT")
    print("=" * 50)

    # Raccolta informazioni
    channel_name = input("📢 Nome del canale Telegram (con @): @").strip()
    if not channel_name.startswith("@"):
        channel_name = "@" + channel_name

    bot_token = input("🤖 Token del bot Telegram: ").strip()

    amazon_access_key = input("🔑 Amazon Access Key: ").strip()
    amazon_secret_key = input("🔐 Amazon Secret Key: ").strip()
    amazon_partner_tag = input("🏷️ Amazon Partner Tag: ").strip()

    channel_description = input("📝 Descrizione del canale: ").strip()

    # Creazione directory
    safe_name = channel_name.replace("@", "").replace(" ", "_").lower()
    new_dir = f"../BOT_{safe_name}"

    print(f"\n📁 Creazione directory: {new_dir}")

    if os.path.exists(new_dir):
        overwrite = input(f"⚠️ Directory {new_dir} esiste già. Sovrascrivere? (y/N): ")
        if overwrite.lower() != 'y':
            print("❌ Setup annullato")
            return
        shutil.rmtree(new_dir)

    # Copia files
    current_dir = Path.cwd()
    shutil.copytree(current_dir, new_dir, ignore=shutil.ignore_patterns(
        '__pycache__', '*.pyc', 'logs', '*.db', 'temp_images', '.git'
    ))

    # Crea configurazione personalizzata
    config_content = f'''#!/usr/bin/env python3
"""
Configurazione per {channel_name}
Generato automaticamente da setup_new_channel.py
"""

# ========================================
# CONFIGURAZIONE TELEGRAM BOT
# ========================================

TELEGRAM_BOT_TOKEN = "{bot_token}"
TELEGRAM_CHANNEL = "{channel_name}"

# ========================================
# CONFIGURAZIONE AMAZON API
# ========================================

AMAZON_ACCESS_KEY = "{amazon_access_key}"
AMAZON_SECRET_KEY = "{amazon_secret_key}"
AMAZON_PARTNER_TAG = "{amazon_partner_tag}"
AMAZON_MARKETPLACE = "www.amazon.it"

# ========================================
# PIANIFICAZIONE MESSAGGI
# ========================================

MIN_HOUR = 4
MAX_HOUR = 22
PAUSE_MINUTES = 5
MESSAGES_PER_BATCH = 5

# ========================================
# FILTRI PRODOTTI
# ========================================

MIN_DISCOUNT_PERCENT = 5
MAX_PRICE = 500
MIN_PRICE = 10
MAX_PRODUCTS_PER_KEYWORD = 10

# ========================================
# CATEGORIE E KEYWORDS - PERSONALIZZA QUI!
# ========================================

PRODUCT_CATEGORIES = {{
    "Automotive": [
        "Yamaha YZF-R1",
        "Kawasaki Ninja ZX-10R",
        "Honda CBR1000RR Fireblade",
        "Ducati Panigale",
        "BMW S 1000 RR",
        "Suzuki GSX-R1000",
        "casco moto",
        "guanti moto",
        "giacca moto",
        "stivali moto",
        "protezioni moto"
    ]
}}

# ========================================
# TEMPLATE MESSAGGI
# ========================================

MESSAGE_TEMPLATES = {{
    "aggressive_discount": {{
        "text": "🔥 <b>SUPER OFFERTA</b> 🔥\\n\\n{{title}}\\n\\n💰 <b>{{price}}</b> <s>{{original_price}}</s>\\n📉 <b>SCONTO {{discount}}%</b>\\n\\n{{description}}\\n\\n👆 Clicca per acquistare",
        "emojis": ["🔥", "💥", "⚡", "💯"]
    }},
    "quality_focused": {{
        "text": "✨ <b>PRODOTTO DI QUALITÀ</b> ✨\\n\\n{{title}}\\n\\n💰 <b>{{price}}</b> <s>{{original_price}}</s>\\n🎯 Sconto {{discount}}%\\n\\n{{description}}\\n\\n🛒 Ordina ora",
        "emojis": ["✨", "⭐", "🎯", "🏆"]
    }}
}}

# ========================================
# CONFIGURAZIONE IMMAGINI
# ========================================

IMAGE_CONFIG = {{
    "watermark_text": "{channel_description}",
    "watermark_opacity": 0.7,
    "watermark_size": 24,
    "discount_badge_color": "#FF0000",
    "output_quality": 85
}}

# ========================================
# SCORING E LOGGING
# ========================================

SCORING_WEIGHTS = {{
    "discount_percent": 0.4,
    "price_range": 0.2,
    "category_match": 0.2,
    "title_quality": 0.1,
    "image_quality": 0.1
}}

LOGGING_CONFIG = {{
    "log_directory": "logs",
    "max_log_days": 7,
    "max_file_size_mb": 10,
    "debug_mode": False
}}

# Compatibilità
TOKEN = TELEGRAM_BOT_TOKEN
CHANNEL_NAME = TELEGRAM_CHANNEL
ACCESS_KEY = AMAZON_ACCESS_KEY
SECRET_KEY = AMAZON_SECRET_KEY
PARTNER_TAG = AMAZON_PARTNER_TAG

def validate_config():
    errors = []
    if not TOKEN: errors.append("❌ Token bot mancante")
    if not CHANNEL_NAME.startswith("@"): errors.append("❌ Nome canale non valido")
    if not ACCESS_KEY: errors.append("❌ Amazon Access Key mancante")
    if errors:
        for error in errors: print(error)
        return False
    return True

if __name__ == "__main__":
    print("🔧 Configurazione per {channel_name}")
    validate_config()
'''

    # Scrivi configurazione
    with open(f"{new_dir}/config.py", 'w', encoding='utf-8') as f:
        f.write(config_content)

    # Crea README personalizzato
    readme_content = f'''# Bot Telegram - {channel_name}

## Configurazione
Canale: {channel_name}
Descrizione: {channel_description}

## Installazione
1. Installa Python 3.13 con Anaconda
2. Installa dipendenze: `pip install -r requirements.txt`
3. Modifica config.py con le tue impostazioni
4. Esegui: `python bot.py`

## Personalizzazione
- Modifica PRODUCT_CATEGORIES in config.py per cambiare prodotti
- Personalizza MESSAGE_TEMPLATES per cambiare stile messaggi
- Regola SCORING_WEIGHTS per priorità prodotti

## Logs
I log si trovano nella cartella `logs/`
Rotazione automatica ogni 7 giorni

## Supporto
Generato da setup_new_channel.py
'''

    with open(f"{new_dir}/README.md", 'w', encoding='utf-8') as f:
        f.write(readme_content)

    # Crea script di avvio
    start_script = f'''@echo off
echo Avvio Bot Telegram per {channel_name}
echo =======================================

cd /d "%~dp0"

echo Controllo configurazione...
python config.py
if errorlevel 1 (
    echo.
    echo ERRORE: Configurazione non valida!
    pause
    exit /b 1
)

echo.
echo Avvio bot...
python bot.py

pause
'''

    with open(f"{new_dir}/start_bot.bat", 'w', encoding='utf-8') as f:
        f.write(start_script)

    print("✅ Setup completato!")
    print(f"📁 Directory: {new_dir}")
    print(f"📢 Canale: {channel_name}")
    print()
    print("🔧 PROSSIMI PASSI:")
    print(f"1. Vai in {new_dir}")
    print("2. Modifica config.py se necessario")
    print("3. Esegui: python -m pip install -r requirements.txt")
    print("4. Avvia: python bot.py o start_bot.bat")
    print()
    print("💡 PERSONALIZZAZIONE:")
    print("- Modifica PRODUCT_CATEGORIES in config.py")
    print("- Personalizza MESSAGE_TEMPLATES")
    print("- Regola SCORING_WEIGHTS")

if __name__ == "__main__":
    setup_new_channel()