"""
Sistema di template dinamici per messaggi Telegram
Crea messaggi personalizzati e variabili per evitare monotonia e migliorare engagement
"""

import random
import logging
from typing import Dict, List, Tuple
from datetime import datetime

logger = logging.getLogger(__name__)

class MessageTemplates:
    def __init__(self):
        """Inizializza il sistema di template dinamici"""

        # Template per diversi tipi di prodotto e occasioni
        self.templates = {
            'aggressive_discount': {
                'weight': 25,  # Probabilità di selezione
                'min_discount': 20,  # Sconto minimo richiesto
                'style': 'urgency'
            },
            'quality_focused': {
                'weight': 30,
                'min_discount': 10,
                'style': 'premium'
            },
            'tech_specifications': {
                'weight': 10,
                'min_discount': 20,
                'style': 'technical'
            },
            'lifestyle_appeal': {
                'weight': 15,
                'min_discount': 10,
                'style': 'lifestyle'
            },
            'limited_time': {
                'weight': 10,
                'min_discount': 25,
                'style': 'scarcity'
            }
        }

        # Emoji contestuali per categorie
        self.category_emojis = {
            'moto_primary': ['🏍️', '🏁', '⚡', '🔥', '💨'],
            'moto_accessories': ['🎯', '🛡️', '💪', '⭐', '🔝'],
            'moto_parts': ['🔧', '⚙️', '🔩', '🛠️', '⚡'],
            'moto_electronics': ['📱', '💻', '🎮', '📡', '🔋'],
            'moto_tuning': ['🚀', '💥', '🔥', '⚡', '🏁']
        }

        # Call-to-action variabili
        self.cta_variants = [
            "⏰ Offerta a tempo limitato!",
            "🔥 Ultimi pezzi disponibili!",
            "💥 Solo per oggi a questo prezzo!",
            "⚡ Promozione lampo - Affrettati!",
            "🎯 Occasione irripetibile!",
            "🚨 Stock limitato - Non aspettare!",
            "⭐ Offerta esclusiva per te!",
            "🔝 Il prezzo più basso dell'anno!",
            "💎 Qualità premium a prezzo scontato!",
            "🏁 Corri a prenderlo prima che finisca!"
        ]

        # Descrizioni dinamiche per categoria
        self.category_descriptions = {
            'moto_primary': [
                "Prestazioni da pista, affidabilità da strada",
                "L'adrenalina pura delle due ruote",
                "Progettata per chi non si accontenta",
                "Tecnologia racing per uso quotidiano",
                "Il sogno di ogni motociclista"
            ],
            'moto_accessories': [
                "Sicurezza e stile si incontrano",
                "Protezione di livello professionale",
                "Comfort e performance unite",
                "L'accessorio che fa la differenza",
                "Qualità che puoi sentire"
            ],
            'moto_parts': [
                "Upgrade che cambia tutto",
                "Prestazioni superiori garantite",
                "Qualità OEM a prezzo vantaggioso",
                "Il ricambio che cercavi",
                "Affidabilità testata in pista"
            ],
            'moto_electronics': [
                "Tecnologia all'avanguardia",
                "Innovazione a portata di mano",
                "Il futuro è già qui",
                "Controllo totale delle prestazioni",
                "Smart technology per moto"
            ]
        }

    def select_template(self, product: Dict) -> str:
        """
        Seleziona il template più adatto per il prodotto

        Args:
            product (Dict): Dati del prodotto

        Returns:
            str: Nome del template selezionato
        """
        discount_percent = product.get('discount_percent', 0)

        # Filtra template applicabili basati sui requisiti
        applicable_templates = []

        for template_name, template_info in self.templates.items():
            if discount_percent >= template_info['min_discount']:
                applicable_templates.extend([template_name] * template_info['weight'])

        if not applicable_templates:
            return 'quality_focused'  # Fallback

        return random.choice(applicable_templates)

    def create_message(self, product: Dict) -> str:
        """
        Crea un messaggio personalizzato per il prodotto

        Args:
            product (Dict): Dati del prodotto

        Returns:
            str: Messaggio HTML formattato
        """
        template_type = self.select_template(product)

        # Determina categoria per personalizzazioni
        category = self._determine_category(product)

        # Seleziona metodo di creazione basato sul template
        if template_type == 'aggressive_discount':
            return self._create_aggressive_discount_message(product, category)
        elif template_type == 'quality_focused':
            return self._create_quality_focused_message(product, category)
        elif template_type == 'tech_specifications':
            return self._create_tech_specs_message(product, category)
        elif template_type == 'lifestyle_appeal':
            return self._create_lifestyle_message(product, category)
        elif template_type == 'limited_time':
            return self._create_limited_time_message(product, category)
        else:
            return self._create_quality_focused_message(product, category)

    def _determine_category(self, product: Dict) -> str:
        """Determina la categoria del prodotto per personalizzazioni"""
        title = product.get('title', '').lower()
        description = product.get('description', '').lower()

        text = f"{title} {description}"

        # Logica di categorizzazione migliorata
        if any(word in text for word in ['moto', 'motocicletta', 'motorcycle', 'bike']):
            return 'moto_primary'
        elif any(word in text for word in ['casco', 'guanti', 'tuta', 'stivali', 'protezioni']):
            return 'moto_accessories'
        elif any(word in text for word in ['scarico', 'freno', 'pneumatico', 'catena']):
            return 'moto_parts'
        elif any(word in text for word in ['centralina', 'navigatore', 'camera']):
            return 'moto_electronics'
        else:
            return 'moto_accessories'  # Default

    def _get_category_emoji(self, category: str) -> str:
        """Ottiene emoji casuale per la categoria"""
        emojis = self.category_emojis.get(category, ['🔥'])
        return random.choice(emojis)

    def _get_category_description(self, category: str) -> str:
        """Ottiene descrizione casuale per la categoria"""
        descriptions = self.category_descriptions.get(category, ["Qualità superiore garantita"])
        return random.choice(descriptions)

    def _create_aggressive_discount_message(self, product: Dict, category: str) -> str:
        """Template aggressivo focalizzato sullo sconto"""
        emoji = self._get_category_emoji(category)
        title = self._format_title(product)

        html = f"🚨 <b>MEGA SCONTO {product.get('discount_percent', 0)}%</b> 🚨\n\n"
        html += f"{emoji} <b>{title}</b> {emoji}\n\n"

        # Aggiunge immagine
        if 'image' in product:
            html += f"<a href='{product['image']}'>&#8205</a>\n"

        # Descrizione energica
        description = self._get_category_description(category)
        html += f"💥 {description}\n\n"

        # Prezzi con enfasi su risparmio
        html += "💰 <b>PREZZO SHOCK:</b>\n"
        if 'original_price' in product:
            html += f"❌ <s>Era: {product['original_price']}€</s>\n"
        html += f"✅ <b>ORA: {product.get('price', 'N/A')}</b>\n"

        if 'savings' in product:
            html += f"💸 <b>RISPARMI {product['savings']}€ SUBITO!</b>\n\n"

        # CTA urgente
        html += random.choice([
            "⚡ <b>SOLO PER OGGI!</b> Non perdere questa occasione!",
            "🔥 <b>STOCK LIMITATO!</b> Ordinalo prima che finisca!",
            "💥 <b>ULTIMI PEZZI!</b> Il prezzo tornerà normale domani!"
        ]) + "\n\n"

        if 'id' in product:
            html += f"📦 Cod: <code>{product['id']}</code>\n\n"

        html += f"<b><a href='{product.get('url', '#')}'></a></b>"

        return html

    def _create_quality_focused_message(self, product: Dict, category: str) -> str:
        """Template focalizzato su qualità e caratteristiche"""
        emoji = self._get_category_emoji(category)
        title = self._format_title(product)

        html = f"{emoji} <b>{title}</b>\n\n"

        # Aggiunge immagine
        if 'image' in product:
            html += f"<a href='{product['image']}'>&#8205</a>\n"

        # Descrizione qualitativa
        description = self._get_category_description(category)
        html += f"⭐ <i>{description}</i>\n\n"

        # Caratteristiche (se disponibili)
        html += "🎯 <b>CARATTERISTICHE PREMIUM:</b>\n"
        html += self._generate_features_list(product, category)

        # Prezzi con focus su valore
        html += "\n💎 <b>PREZZO ESCLUSIVO:</b>\n"
        if 'discount_percent' in product and product['discount_percent'] > 0:
            html += f"🔥 Sconto {product['discount_percent']}% applicato\n"
        if 'original_price' in product:
            html += f"~~{product['original_price']}€~~ ➜ "
        html += f"<b>{product.get('price', 'N/A')}</b>\n"

        if 'savings' in product:
            html += f"✅ Risparmi: <b>{product['savings']}€</b>\n\n"

        # CTA qualitativo
        html += random.choice([
            "🚚 Spedizione gratuita • 🔒 Garanzia inclusa",
            "⚡ Disponibilità immediata • 🎯 Qualità garantita",
            "🏆 Prodotto premium • 💯 Soddisfatti o rimborsati"
        ]) + "\n\n"

        if 'id' in product:
            html += f"🏷️ Codice: <code>{product['id']}</code>\n\n"

        html += f"<b><a href='{product.get('url', '#')}'></a></b>"

        return html

    def _create_tech_specs_message(self, product: Dict, category: str) -> str:
        """Template tecnico con specifiche"""
        emoji = self._get_category_emoji(category)
        title = self._format_title(product)

        # Variabilità nelle intestazioni tecniche
        tech_headers = [
            "🔧 <b>DETTAGLI TECNICI</b>",
            "⚙️ <b>SPECIFICHE PRODOTTO</b>",
            "📋 <b>INFO TECNICHE</b>",
            "🛠️ <b>CARATTERISTICHE</b>"
        ]
        html = f"{random.choice(tech_headers)}\n"
        html += f"{emoji} <b>{title}</b>\n\n"

        # Aggiunge immagine
        if 'image' in product:
            html += f"<a href='{product['image']}'>&#8205</a>\n"

        # Specifiche tecniche simulate
        html += "📋 <b>SPECIFICHE:</b>\n"
        html += self._generate_tech_specs(product, category)

        # Descrizione tecnica
        description = self._get_category_description(category)
        html += f"\n⚙️ {description}\n\n"

        # Prezzi con focus tecnico
        html += "💰 <b>ANALISI PREZZO:</b>\n"
        if 'original_price' in product:
            html += f"📈 Prezzo di listino: {product['original_price']}€\n"
        html += f"📉 <b>Prezzo attuale: {product.get('price', 'N/A')}</b>\n"

        if 'discount_percent' in product:
            html += f"📊 Sconto applicato: {product['discount_percent']}%\n"
        if 'savings' in product:
            html += f"💵 Vantaggio economico: {product['savings']}€\n\n"

        # CTA tecnico
        html += random.choice([
            "🔬 Specifiche verificate • ✅ Qualità certificata",
            "⚙️ Compatibilità garantita • 🛠️ Installazione semplice",
            "📐 Misure precise • 🏭 Produzione controllata"
        ]) + "\n\n"

        if 'id' in product:
            html += f"🔍 Part Number: <code>{product['id']}</code>\n\n"

        html += f"<b><a href='{product.get('url', '#')}'></a></b>"

        return html

    def _create_lifestyle_message(self, product: Dict, category: str) -> str:
        """Template lifestyle/emozionale"""
        emoji = self._get_category_emoji(category)
        title = self._format_title(product)

        html = f"{emoji} <b>{title}</b>\n\n"

        # Aggiunge immagine
        if 'image' in product:
            html += f"<a href='{product['image']}'>&#8205</a>\n"

        # Messaggio emozionale
        lifestyle_messages = [
            "🏁 Vivi la tua passione al massimo",
            "💨 Sentiti libero su ogni strada",
            "🌟 Distinguiti dalla massa",
            "🔥 Accendi la tua adrenalina",
            "⚡ Supera ogni limite"
        ]
        html += f"{random.choice(lifestyle_messages)}\n\n"

        # Benefici emotivi
        html += "✨ <b>PERCHÉ SCEGLIERLO:</b>\n"
        benefits = self._generate_lifestyle_benefits(category)
        html += benefits

        # Prezzi con focus su valore
        html += "\n🎁 <b>OFFERTA SPECIALE:</b>\n"
        if 'discount_percent' in product:
            html += f"🎯 {product['discount_percent']}% di sconto esclusivo\n"
        html += f"💎 <b>Solo {product.get('price', 'N/A')}</b>"
        if 'original_price' in product:
            html += f" invece di {product['original_price']}€"
        html += "\n"

        if 'savings' in product:
            html += f"🎉 Un affare da {product['savings']}€ di risparmio!\n\n"

        # CTA emozionale
        html += random.choice([
            "🚀 Non rimandare i tuoi sogni!",
            "💫 Il momento perfetto è adesso!",
            "🎯 Trasforma la tua esperienza di guida!",
            "⭐ Regala a te stesso il meglio!"
        ]) + "\n\n"

        if 'id' in product:
            html += f"🏷️ Ref: <code>{product['id']}</code>\n\n"

        html += f"<b><a href='{product.get('url', '#')}'></a></b>"

        return html

    def _create_limited_time_message(self, product: Dict, category: str) -> str:
        """Template con scarsità e urgenza"""
        emoji = self._get_category_emoji(category)
        title = self._format_title(product)

        html = "⏰ <b>OFFERTA LAMPO</b> ⏰\n\n"
        html += f"{emoji} <b>{title}</b> {emoji}\n\n"

        # Aggiunge immagine
        if 'image' in product:
            html += f"<a href='{product['image']}'>&#8205</a>\n"

        # Messaggi di urgenza
        urgency_messages = [
            "🚨 Solo per le prossime ore!",
            "⚡ Offerta valida fino a esaurimento scorte!",
            "🔥 Ultimi pezzi rimasti!",
            "💥 Promozione irripetibile!"
        ]
        html += f"{random.choice(urgency_messages)}\n\n"

        # Timer simulato
        hours = random.randint(2, 23)
        minutes = random.randint(10, 59)
        html += f"⏳ <b>Tempo rimasto: {hours}h {minutes}m</b>\n\n"

        # Descrizione
        description = self._get_category_description(category)
        html += f"🎯 {description}\n\n"

        # Prezzi con urgenza
        html += "💥 <b>PREZZO SHOCK LIMITATO:</b>\n"
        if 'original_price' in product:
            html += f"❌ <s>{product['original_price']}€</s>\n"
        html += f"✅ <b>SOLO {product.get('price', 'N/A')} ADESSO!</b>\n"

        if 'savings' in product:
            html += f"💸 <b>RISPARMI {product['savings']}€!</b>\n\n"

        # CTA di urgenza
        html += random.choice([
            "🏃‍♂️ CORRI! Sta andando a ruba!",
            "⚡ ORDINA ORA prima che finisca!",
            "🚨 NON ASPETTARE! Potrebbe essere troppo tardi!",
            "💨 VOLA! Il prezzo torna normale domani!"
        ]) + "\n\n"

        # Stock simulato
        stock = random.randint(2, 8)
        html += f"📦 Solo {stock} pezzi rimasti in magazzino\n\n"

        if 'id' in product:
            html += f"🏷️ Cod: <code>{product['id']}</code>\n\n"

        html += f"<b><a href='{product.get('url', '#')}'></a></b>"

        return html

    def _format_title(self, product: Dict) -> str:
        """Formatta il titolo del prodotto"""
        title = product.get('title', 'Prodotto Speciale')

        # Rimuove caratteri eccessivi
        title = title.replace('🔥', '').replace('💥', '').replace('⚡', '')
        title = ' '.join(title.split())  # Rimuove spazi multipli

        # Limita lunghezza
        if len(title) > 80:
            title = title[:77] + "..."

        return title

    def _generate_features_list(self, product: Dict, category: str) -> str:
        """Genera lista di caratteristiche basata sulla categoria"""
        features_by_category = {
            'moto_primary': [
                "▫️ Prestazioni racing certificate",
                "▫️ Design aerodinamico avanzato",
                "▫️ Tecnologia di ultima generazione"
            ],
            'moto_accessories': [
                "▫️ Materiali premium resistenti",
                "▫️ Comfort ergonomico superiore",
                "▫️ Protezione certificata"
            ],
            'moto_parts': [
                "▫️ Compatibilità OEM garantita",
                "▫️ Installazione plug & play",
                "▫️ Prestazioni migliorate"
            ],
            'moto_electronics': [
                "▫️ Tecnologia smart integrata",
                "▫️ Connettività wireless",
                "▫️ Interface user-friendly"
            ]
        }

        features = features_by_category.get(category, features_by_category['moto_accessories'])
        selected_features = random.sample(features, min(3, len(features)))

        return '\n'.join(selected_features)

    def _generate_tech_specs(self, product: Dict, category: str) -> str:
        """Genera specifiche tecniche simulate"""
        specs_by_category = {
            'moto_primary': [
                "▫️ Potenza: Ottimizzata",
                "▫️ Peso: Ultraleggero",
                "▫️ Materiali: Carbonio/Alluminio"
            ],
            'moto_accessories': [
                "▫️ Certificazione: ECE/DOT",
                "▫️ Materiale: Fibra composita",
                "▫️ Ventilazione: Sistema avanzato"
            ],
            'moto_parts': [
                "▫️ Tolleranze: Precisione industriale",
                "▫️ Finitura: Anodizzata/Cromata",
                "▫️ Durabilità: Testata in pista"
            ],
            'moto_electronics': [
                "▫️ Display: Alta risoluzione",
                "▫️ Connettività: Bluetooth/WiFi",
                "▫️ Autonomia: Lunga durata"
            ]
        }

        specs = specs_by_category.get(category, specs_by_category['moto_accessories'])
        return '\n'.join(specs)

    def _generate_lifestyle_benefits(self, category: str) -> str:
        """Genera benefici lifestyle per categoria"""
        benefits_by_category = {
            'moto_primary': [
                "▫️ Esperienze di guida indimenticabili",
                "▫️ Prestazioni che fanno la differenza",
                "▫️ Stile riconoscibile ovunque"
            ],
            'moto_accessories': [
                "▫️ Sicurezza per te e la tua famiglia",
                "▫️ Comfort in ogni viaggio",
                "▫️ Stile che ti rappresenta"
            ],
            'moto_parts': [
                "▫️ Affidabilità in ogni situazione",
                "▫️ Prestazioni superiori garantite",
                "▫️ Manutenzione semplificata"
            ],
            'moto_electronics': [
                "▫️ Controllo totale a portata di mano",
                "▫️ Tecnologia che semplifica la vita",
                "▫️ Connessione sempre attiva"
            ]
        }

        benefits = benefits_by_category.get(category, benefits_by_category['moto_accessories'])
        return '\n'.join(benefits)