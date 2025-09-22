# 🤖 Amazon Deals Bot per Telegram

> **Un bot intelligente che trova le migliori offerte Amazon e le condivide automaticamente sul tuo canale Telegram!**

Sviluppato con ❤️ da [**ISIPC.COM**](https://isipc.com) - La tua agenzia di fiducia per soluzioni digitali innovative!

---

## 🎯 Cosa fa questo bot?

Immagina di avere un assistente personale che:
- 🔍 **Cerca** continuamente le migliori offerte su Amazon
- 🧠 **Analizza** i prodotti con un sistema di scoring intelligente
- 📸 **Crea** immagini accattivanti con badge sconto
- 📱 **Pubblica** automaticamente sul tuo canale Telegram
- 💰 **Guadagna** con il programma Amazon Associates

**È come avere un team di marketing che lavora 24/7 per te!**

---

## ✨ Funzionalità che ti faranno innamorare

### 🎨 **Immagini Professionali**
- Badge sconto colorati e accattivanti
- Watermark personalizzato con il tuo brand
- Elaborazione automatica delle immagini Amazon

### 🧠 **Intelligenza Artificiale**
- Sistema di scoring che valuta i prodotti
- Filtra automaticamente le offerte migliori
- Evita duplicati e spam

### 📊 **Controllo Totale**
- Orari di pubblicazione personalizzabili
- Filtri per prezzo, sconto e categoria
- Messaggi con template professionali

### 🔧 **Facilità d'Uso**
- Configurazione semplice e intuitiva
- Log dettagliati per monitorare tutto
- Sistema di backup automatico

---

## 🚀 Come iniziare (Facilissimo!)

### 1️⃣ **Prepara l'Ambiente**
```bash
# Clona il progetto
git clone https://github.com/tuousername/amazon-telegram-bot.git
cd amazon-telegram-bot

# Installa le dipendenze
pip install -r requirements.txt
```

### 2️⃣ **Ottieni le Credenziali**

**Per Telegram:**
1. Vai su [@BotFather](https://t.me/BotFather) su Telegram
2. Crea un nuovo bot con `/newbot`
3. Salva il token che ti viene dato

**Per Amazon:**
1. Registrati al [Programma Amazon Associates](https://programma-affiliazione.amazon.it/)
2. Richiedi l'accesso alle [Amazon API](https://webservices.amazon.com/paapi5/documentation/)
3. Ottieni le tue chiavi API

### 3️⃣ **Configura il Bot**
```bash
# Copia il file di esempio
cp config.example.py config.py

# Modifica con le tue credenziali
nano config.py
```

### 4️⃣ **Avvia e Goditi i Risultati!**
```bash
python bot.py
```

**E voilà! Il tuo bot inizierà a lavorare per te! 🎉**

---

## 🛠️ Configurazione Dettagliata

Nel file `config.py` puoi personalizzare tutto:

```python
# Le tue credenziali
TELEGRAM_BOT_TOKEN = "il-tuo-token-qui"
TELEGRAM_CHANNEL = "@tuocanale"

# Filtri intelligenti
MIN_DISCOUNT_PERCENT = 10  # Solo sconti superiori al 10%
MAX_PRICE = 100.0         # Massimo 100€
MIN_RATING = 4.0          # Solo prodotti con 4+ stelle

# Il tuo brand
BRAND_NAME = "ISIPC.COM"
BRAND_URL = "https://isipc.com"
```

---

## 📁 Struttura del Progetto

```
amazon-telegram-bot/
├── 🤖 bot.py                    # Il cervello del bot
├── ⚙️ config.py                 # La tua configurazione
├── 🎨 image_processor.py        # Magia delle immagini
├── 📊 product_scorer.py         # Sistema di scoring
├── 📝 message_templates.py      # Template dei messaggi
├── 🔍 amazon_api.py            # Connessione Amazon
├── 📋 requirements.txt         # Dipendenze Python
└── 📚 README.md               # Questa guida
```

---

## 🎯 Esempi di Messaggi

Il bot crea messaggi professionali come questo:

```
🔥 OFFERTA IMPERDIBILE! 🔥

🎧 Cuffie Wireless Premium
💰 Era 89€ → Ora solo 45€
🏷️ SCONTO DEL 49%

⭐⭐⭐⭐⭐ (1,247 recensioni)

🚀 Powered by ISIPC.COM
🌐 https://isipc.com
```

---

## 🤝 Supporto e Assistenza

### 🆘 **Hai Bisogno di Aiuto?**

**ISIPC.COM è qui per te!**

- 🌐 **Sito Web**: [isipc.com](https://isipc.com)
- 📧 **Email**: info@isipc.com
- 💬 **Consulenza**: Contattaci per supporto personalizzato
- 🛠️ **Personalizzazioni**: Adattiamo il bot alle tue esigenze

### 🐛 **Hai Trovato un Bug?**
Apri una [Issue su GitHub](https://github.com/tuousername/amazon-telegram-bot/issues) - risolveremo tutto!

### 💡 **Hai un'Idea Geniale?**
Condividila con noi! Siamo sempre alla ricerca di nuove funzionalità.

---

## 📈 Perché Scegliere ISIPC.COM?

### 🏆 **Esperienza Comprovata**
- Anni di esperienza nello sviluppo di bot
- Centinaia di progetti realizzati con successo
- Team di esperti sempre aggiornati

### 🎯 **Soluzioni Su Misura**
- Bot personalizzati per ogni esigenza
- Integrazione con qualsiasi piattaforma
- Supporto tecnico dedicato

### 🚀 **Innovazione Continua**
- Utilizziamo le tecnologie più avanzate
- Aggiornamenti costanti e miglioramenti
- Sempre un passo avanti alla concorrenza

---

## 📄 Licenza

Questo progetto è rilasciato sotto licenza MIT. Sei libero di usarlo, modificarlo e distribuirlo!

---

## 🙏 Ringraziamenti

Un ringraziamento speciale a tutti coloro che hanno contribuito a questo progetto e alla fantastica community open source!

---

<div align="center">

### 🚀 **Pronto a Iniziare la Tua Avventura nel Marketing Automatizzato?**

**[Contatta ISIPC.COM Oggi Stesso!](https://isipc.com)**

---

*Fatto con ❤️ da [ISIPC.COM](https://isipc.com) - Trasformiamo le tue idee in realtà digitali!*

</div>