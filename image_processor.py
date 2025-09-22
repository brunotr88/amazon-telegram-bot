from PIL import Image, ImageDraw, ImageFont
import requests
from io import BytesIO
import logging
import os
from advanced_image_processor import AdvancedImageProcessor  # Nuovo sistema avanzato

logger = logging.getLogger(__name__)

class ImageProcessor:
    def __init__(self, font_path='Arial.ttf', font_size=24,
                 discount_font_size=None, price_font_size=None, original_price_font_size=None,
                 discount_color='#FF0000', price_color='#008000', original_price_color='#666666',
                 bg_color='#FFFFFF'):
        """
        Inizializza il processore di immagini con le impostazioni di stile
        Ora utilizza il sistema avanzato di elaborazione immagini
        """
        # Configurazioni legacy per compatibilità
        self.font_path = font_path
        self.font_size = font_size
        self.discount_font_size = discount_font_size if discount_font_size is not None else font_size + 6
        self.price_font_size = price_font_size if price_font_size is not None else font_size + 4
        self.original_price_font_size = original_price_font_size if original_price_font_size is not None else font_size
        self.discount_color = discount_color
        self.price_color = price_color
        self.original_price_color = original_price_color
        self.bg_color = bg_color

        # Inizializza sistema avanzato
        self.advanced_processor = AdvancedImageProcessor()

        # Creiamo una directory temporanea per le immagini elaborate
        os.makedirs('temp_images', exist_ok=True)

        logger.info("ImageProcessor inizializzato con sistema avanzato di elaborazione")
    
    def _get_default_font(self, size):
        """
        Ottieni un font di default se quello specificato non è disponibile
        """
        try:
            return ImageFont.truetype(self.font_path, size)
        except IOError:
            logger.warning(f"Font {self.font_path} non trovato, provo con Arial")
            # Se il font specificato non è disponibile, usiamo il font di default
            try:
                # Prova con Arial
                return ImageFont.truetype("arial.ttf", size)
            except IOError:
                logger.warning("Font Arial non trovato, uso font di default")
                # Se Arial non è disponibile, usa il font di default
                return ImageFont.load_default()
    
    def download_image(self, image_url):
        """
        Scarica un'immagine da un URL
        
        Args:
            image_url (str): URL dell'immagine da scaricare
            
        Returns:
            Image: Oggetto immagine PIL o None se il download fallisce
        """
        if not image_url:
            logger.error("URL immagine mancante")
            return None
            
        if not isinstance(image_url, str) or not image_url.startswith("http"):
            logger.error(f"URL immagine non valido: {image_url}")
            return None
            
        try:
            # Aggiungi header per evitare blocchi da parte dei server
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.9,it;q=0.8',
                'Referer': 'https://www.google.com/'
            }
            
            # Aumenta il timeout per connessioni lente
            response = requests.get(
                image_url, 
                headers=headers, 
                timeout=20,
                stream=True,
                allow_redirects=True
            )
            
            if response.status_code == 200:
                try:
                    # Ottieni i dati dell'immagine
                    img_data = BytesIO(response.content)
                    
                    # Verifica che i dati siano effettivamente un'immagine
                    try:
                        img = Image.open(img_data)
                        img.verify()  # Verifica che l'immagine sia valida
                        img_data.seek(0)  # Resetta il puntatore del BytesIO
                        img = Image.open(img_data)  # Riapri l'immagine
                        logger.info(f"Immagine scaricata e verificata: {img.format}, {img.size}")
                        return img
                    except Exception as img_err:
                        logger.error(f"Dati ricevuti non sono un'immagine valida: {str(img_err)}")
                        return None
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
    
    def process_image(self, image_url, discount=None, current_price=None, original_price=None):
        """
        Elabora immagine con sistema avanzato: watermark, badge sconto, ottimizzazioni

        Args:
            image_url (str): URL dell'immagine del prodotto
            discount (str): Percentuale di sconto (opzionale)
            current_price (str): Prezzo scontato
            original_price (str): Prezzo originale

        Returns:
            BytesIO: Immagine elaborata come oggetto BytesIO o None se elaborazione fallisce
        """
        try:
            logger.info(f"🎨 Elaborazione avanzata immagine con sconto {discount}%")

            # Converte discount in int se necessario
            discount_percent = 0
            if discount:
                try:
                    if isinstance(discount, (int, float)):
                        discount_percent = int(discount)
                    else:
                        discount_percent = int(float(str(discount).replace('%', '').strip()))
                except (ValueError, TypeError):
                    logger.warning(f"Impossibile convertire sconto: {discount}")
                    discount_percent = 0

            # Usa il nuovo sistema avanzato
            processed_image = self.advanced_processor.process_product_image(
                image_url=image_url,
                discount_percent=discount_percent
            )

            if processed_image:
                logger.info("✅ Immagine elaborata con successo dal sistema avanzato")
                return processed_image
            else:
                logger.warning("⚠️ Sistema avanzato fallito, uso metodo legacy")
                # Fallback al metodo legacy se il sistema avanzato fallisce
                return self._legacy_process_image(image_url, discount, current_price, original_price)

        except Exception as e:
            logger.error(f"Errore nel processamento avanzato: {str(e)}")
            # Fallback al metodo legacy
            return self._legacy_process_image(image_url, discount, current_price, original_price)

    def _legacy_process_image(self, image_url, discount=None, current_price=None, original_price=None):
        """
        Metodo legacy di elaborazione immagini (fallback)
        """
        try:
            # Scarica l'immagine
            img = self.download_image(image_url)
            if img is None:
                logger.warning("Impossibile scaricare l'immagine. Utilizzo immagine di fallback")
                # Crea un'immagine con sfondo bianco come fallback
                try:
                    img = Image.new('RGB', (800, 600), color=self.bg_color)
                    draw = ImageDraw.Draw(img)
                    fallback_font = self._get_default_font(24)
                    draw.text((400, 300), "Immagine non disponibile", fill="#000000", font=fallback_font, anchor="mm")
                    logger.info("Creata immagine di fallback")
                except Exception as fb_err:
                    logger.error(f"Errore nella creazione dell'immagine di fallback: {str(fb_err)}")
                    return None
            
            # Converti immagini RGBA a RGB se necessario
            if img.mode == 'RGBA':
                img = img.convert('RGB')
            
            # Ottieni le dimensioni dell'immagine
            width, height = img.size
            
            # Definisci le dimensioni target per lo standard 800x800
            target_size = 800
            
            # Determina il lato più lungo per preservare le proporzioni
            max_dimension = max(width, height)
            
            # Calcola le dimensioni ridimensionate mantenendo le proporzioni
            if max_dimension > 0:  # Evita divisione per zero
                scale_factor = (target_size - 200) / max_dimension  # Lascia un po' di margine
                new_width = int(width * scale_factor)
                new_height = int(height * scale_factor)
            else:
                new_width, new_height = 600, 600  # Dimensioni di fallback
            
            # Ridimensiona l'immagine
            img = img.resize((new_width, new_height), Image.LANCZOS)
            
            # Crea una nuova immagine 800x800 con sfondo bianco
            standard_img = Image.new('RGB', (target_size, target_size), color=self.bg_color)
            
            # Posiziona l'immagine ridimensionata al centro
            paste_x = (target_size - new_width) // 2
            paste_y = (target_size - new_height) // 2 - 50  # Sposta leggermente verso l'alto per fare spazio al testo
            
            standard_img.paste(img, (paste_x, paste_y))
            
            # Prepara per disegnare il testo
            draw = ImageDraw.Draw(standard_img)
            
            # Carica i font con le dimensioni specificate
            discount_font = self._get_default_font(self.discount_font_size)
            price_font = self._get_default_font(self.price_font_size)
            original_price_font = self._get_default_font(self.original_price_font_size)
            
            # Calcola le posizioni per il testo
            center_x = target_size // 2
            text_start_y = paste_y + new_height + 20  # 20px di spazio dopo l'immagine
            
            # Calcola lo spazio tra le righe in base alla dimensione del font più grande
            max_font_size = max(self.discount_font_size, self.price_font_size, self.original_price_font_size)
            y_spacing = max_font_size + 8  # Spazio tra le righe
            
            # Assicurati che i valori siano in un formato valido
            if discount:
                try:
                    if isinstance(discount, (int, float)):
                        discount_value = int(discount)
                    else:
                        discount_value = int(float(str(discount).replace('%', '').strip()))
                    discount_text = f"-{discount_value}%"
                except (ValueError, TypeError):
                    logger.error(f"Errore nella conversione dello sconto: {discount}")
                    discount_text = None
            else:
                discount_text = None
            
            # Pulizia e formattazione dei prezzi
            if current_price:
                if isinstance(current_price, (int, float)):
                    current_price = f"{current_price:.2f}€".replace('.', ',')
                elif '€' not in current_price:
                    current_price = f"{current_price}€"
                logger.info(f"Prezzo corrente formatato: {current_price}")
            
            if original_price:
                if isinstance(original_price, (int, float)):
                    original_price = f"{original_price:.2f}€".replace('.', ',')
                elif '€' not in original_price:
                    original_price = f"{original_price}€"
                logger.info(f"Prezzo originale formatato: {original_price}")
            
            current_y = text_start_y
            
            # Assicuriamoci che abbiamo dei valori validi da mostrare
            values_to_display = []
            
            if discount_text:
                values_to_display.append(("discount", discount_text, self.discount_color, discount_font))
            
            if current_price:
                values_to_display.append(("current", current_price, self.price_color, price_font))
            
            if original_price:
                values_to_display.append(("original", original_price, self.original_price_color, original_price_font))
            
            # Stampa valori di debug
            logger.info(f"Valori da visualizzare: {values_to_display}")
            
            # Se non c'è niente da visualizzare, restituiamo l'immagine senza modifiche
            if not values_to_display:
                logger.warning("Nessun valore di prezzo da visualizzare nell'immagine")
                # Converti l'immagine in BytesIO per inviarla
                output = BytesIO()
                standard_img.save(output, format='JPEG')
                output.seek(0)
                return output
            
            # Disegna i valori
            for value_type, text, color, font in values_to_display:
                # Gestione sicura del disegno del testo con diversi modi per ottenere le dimensioni
                try:
                    # Disegna il testo
                    draw.text((center_x, current_y), text, fill=color, font=font, anchor="mm")
                    
                    # Se è il prezzo originale, aggiungi il barrato
                    if value_type == "original":
                        # Calcola la larghezza del testo per il barrato
                        text_width = 0
                        try:
                            # Metodo per Pillow >= 8.0.0
                            text_width = draw.textlength(text, font=font)
                        except AttributeError:
                            try:
                                # Metodo per versioni più vecchie
                                text_width = font.getlength(text)
                            except AttributeError:
                                # Fallback ulteriore per versioni ancora più vecchie
                                text_width = font.getsize(text)[0]
                        
                        # Disegna la linea di barrato
                        line_y = current_y
                        draw.line([(center_x - text_width/2, line_y), (center_x + text_width/2, line_y)], 
                                fill=color, width=2)
                except Exception as text_err:
                    logger.error(f"Errore nel disegnare il testo '{text}': {str(text_err)}")
                
                current_y += y_spacing
            
            # Salva l'immagine con ottimizzazione per migliore qualità/dimensione
            try:
                output = BytesIO()
                standard_img.save(output, format='JPEG', quality=85, optimize=True)
                output.seek(0)
                logger.info(f"Immagine salvata con successo: {len(output.getvalue())} bytes")
                return output
            except Exception as save_err:
                logger.error(f"Errore nel salvataggio dell'immagine: {str(save_err)}")
                return None
            
        except Exception as e:
            logger.error(f"Errore durante l'elaborazione dell'immagine: {str(e)}")
            return None
    
    def calculate_discount_percentage(self, current_price, original_price):
        """
        Calcola la percentuale di sconto
        
        Args:
            current_price (str/float): Prezzo scontato
            original_price (str/float): Prezzo originale
            
        Returns:
            int: Percentuale di sconto arrotondata
        """
        try:
            # Converti i prezzi in float se sono stringhe
            if isinstance(current_price, str):
                current = float(current_price.replace('€', '').replace(',', '.').strip())
            else:
                current = float(current_price)
                
            if isinstance(original_price, str):
                original = float(original_price.replace('€', '').replace(',', '.').strip())
            else:
                original = float(original_price)
            
            # Log dei valori per debug
            logger.info(f"Calcolo sconto - Prezzo corrente: {current}, Prezzo originale: {original}")
            
            # Verifica valori validi
            if original <= 0:
                logger.warning("Prezzo originale non valido (zero o negativo)")
                return 0
            
            # Verifica che il prezzo attuale sia effettivamente scontato
            if current >= original:
                logger.warning(f"Prezzo attuale ({current}) non è scontato rispetto al prezzo originale ({original})")
                return 0
                
            discount = ((original - current) / original) * 100
            # Assicurati che lo sconto sia sempre positivo e non eccessivo
            discount = max(0, min(discount, 99))  # Limita lo sconto tra 0% e 99%
            
            logger.info(f"Sconto calcolato: {discount:.2f}%")
            return int(round(discount))
        except Exception as e:
            logger.error(f"Errore nel calcolo della percentuale di sconto: {str(e)}")
            return 0