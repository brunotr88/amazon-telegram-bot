"""
Sistema avanzato di elaborazione immagini per il bot Telegram
Aggiunge watermark, badge sconto, ottimizzazioni e miglioramenti professionali
"""

import os
import logging
import requests
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from io import BytesIO
import math
from typing import Optional, Tuple

logger = logging.getLogger(__name__)

class AdvancedImageProcessor:
    def __init__(self):
        """Inizializza il processore avanzato di immagini"""

        # Directory per immagini temporanee
        self.temp_dir = "temp_images"
        os.makedirs(self.temp_dir, exist_ok=True)

        # Configurazioni avanzate
        self.watermark_config = {
            'text': '@Passione2RuoteRacing',
            'opacity': 0.6,
            'position': 'bottom_right',
            'font_size_ratio': 0.04,  # Percentuale della larghezza immagine
            'color': (255, 255, 255, 155)  # Bianco semi-trasparente
        }

        self.discount_badge_config = {
            'min_discount': 10,  # Sconto minimo per mostrare badge
            'badge_size_ratio': 0.15,  # Percentuale della diagonale immagine
            'colors': {
                'background': (220, 53, 69),  # Rosso intenso
                'text': (255, 255, 255),      # Bianco
                'border': (139, 0, 0)         # Rosso scuro
            },
            'position': 'top_right'
        }

        # Ottimizzazioni qualità
        self.enhancement_config = {
            'contrast_factor': 1.1,      # Leggero aumento contrasto
            'sharpness_factor': 1.05,    # Leggera nitidezza
            'color_factor': 1.08,        # Leggero aumento saturazione
            'brightness_factor': 1.02    # Leggero aumento luminosità
        }

        # Configurazioni output
        self.output_config = {
            'max_width': 1200,      # Larghezza massima
            'max_height': 1200,     # Altezza massima
            'quality': 90,          # Qualità JPEG
            'format': 'JPEG'        # Formato output
        }

    def download_image(self, image_url: str) -> Optional[Image.Image]:
        """
        Scarica un'immagine da URL con gestione errori avanzata

        Args:
            image_url (str): URL dell'immagine

        Returns:
            Optional[Image.Image]: Immagine PIL o None se fallisce
        """
        if not image_url or not isinstance(image_url, str):
            logger.error("URL immagine non valido")
            return None

        try:
            # Headers per evitare blocchi
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.9',
                'Referer': 'https://www.amazon.it/',
                'Accept-Encoding': 'gzip, deflate, br',
                'DNT': '1',
                'Connection': 'keep-alive'
            }

            response = requests.get(
                image_url,
                headers=headers,
                timeout=25,
                stream=True,
                allow_redirects=True
            )

            if response.status_code == 200:
                try:
                    img_data = BytesIO(response.content)
                    image = Image.open(img_data)

                    # Converte in RGB se necessario
                    if image.mode in ('RGBA', 'LA', 'P'):
                        # Crea sfondo bianco per trasparenze
                        rgb_image = Image.new('RGB', image.size, (255, 255, 255))
                        if image.mode == 'P':
                            image = image.convert('RGBA')
                        rgb_image.paste(image, mask=image.split()[-1] if len(image.split()) > 3 else None)
                        image = rgb_image
                    elif image.mode != 'RGB':
                        image = image.convert('RGB')

                    logger.info(f"Immagine scaricata: {image.size[0]}x{image.size[1]}")
                    return image

                except Exception as e:
                    logger.error(f"Errore nel processamento immagine: {str(e)}")
                    return None
            else:
                logger.warning(f"Download fallito - Status: {response.status_code}")
                return None

        except Exception as e:
            logger.error(f"Errore nel download immagine: {str(e)}")
            return None

    def enhance_image_quality(self, image: Image.Image) -> Image.Image:
        """
        Migliora la qualità dell'immagine con ottimizzazioni automatiche

        Args:
            image (Image.Image): Immagine da migliorare

        Returns:
            Image.Image: Immagine ottimizzata
        """
        try:
            enhanced = image.copy()

            # Migliora contrasto
            contrast_enhancer = ImageEnhance.Contrast(enhanced)
            enhanced = contrast_enhancer.enhance(self.enhancement_config['contrast_factor'])

            # Migliora nitidezza
            sharpness_enhancer = ImageEnhance.Sharpness(enhanced)
            enhanced = sharpness_enhancer.enhance(self.enhancement_config['sharpness_factor'])

            # Migliora saturazione colori
            color_enhancer = ImageEnhance.Color(enhanced)
            enhanced = color_enhancer.enhance(self.enhancement_config['color_factor'])

            # Migliora luminosità (molto leggera)
            brightness_enhancer = ImageEnhance.Brightness(enhanced)
            enhanced = brightness_enhancer.enhance(self.enhancement_config['brightness_factor'])

            logger.debug("Qualità immagine migliorata")
            return enhanced

        except Exception as e:
            logger.error(f"Errore nel miglioramento qualità: {str(e)}")
            return image

    def resize_image(self, image: Image.Image) -> Image.Image:
        """
        Ridimensiona l'immagine mantenendo proporzioni

        Args:
            image (Image.Image): Immagine da ridimensionare

        Returns:
            Image.Image: Immagine ridimensionata
        """
        try:
            max_width = self.output_config['max_width']
            max_height = self.output_config['max_height']

            # Calcola nuove dimensioni mantenendo proporzioni
            width, height = image.size

            if width <= max_width and height <= max_height:
                return image

            # Calcola fattore di scala
            width_ratio = max_width / width
            height_ratio = max_height / height
            scale_factor = min(width_ratio, height_ratio)

            new_width = int(width * scale_factor)
            new_height = int(height * scale_factor)

            # Ridimensiona con algoritmo di alta qualità
            resized = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            logger.debug(f"Immagine ridimensionata: {width}x{height} -> {new_width}x{new_height}")

            return resized

        except Exception as e:
            logger.error(f"Errore nel ridimensionamento: {str(e)}")
            return image

    def add_watermark(self, image: Image.Image) -> Image.Image:
        """
        Aggiunge watermark del canale all'immagine

        Args:
            image (Image.Image): Immagine base

        Returns:
            Image.Image: Immagine con watermark
        """
        try:
            width, height = image.size

            # Crea layer trasparente per watermark
            watermark_layer = Image.new('RGBA', (width, height), (0, 0, 0, 0))
            draw = ImageDraw.Draw(watermark_layer)

            # Calcola dimensione font basata su larghezza immagine
            font_size = int(width * self.watermark_config['font_size_ratio'])
            font_size = max(12, min(font_size, 40))  # Limiti ragionevoli

            # Carica font (con fallback)
            font = self._get_font(font_size)

            # Calcola dimensioni testo
            watermark_text = self.watermark_config['text']
            bbox = draw.textbbox((0, 0), watermark_text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]

            # Posiziona watermark
            margin = 10
            position = self.watermark_config['position']

            if position == 'bottom_right':
                x = width - text_width - margin
                y = height - text_height - margin
            elif position == 'bottom_left':
                x = margin
                y = height - text_height - margin
            elif position == 'top_right':
                x = width - text_width - margin
                y = margin
            elif position == 'top_left':
                x = margin
                y = margin
            else:  # center
                x = (width - text_width) // 2
                y = (height - text_height) // 2

            # Disegna watermark con ombra
            shadow_offset = 2
            # Ombra
            draw.text(
                (x + shadow_offset, y + shadow_offset),
                watermark_text,
                font=font,
                fill=(0, 0, 0, 100)  # Ombra nera semi-trasparente
            )
            # Testo principale
            draw.text(
                (x, y),
                watermark_text,
                font=font,
                fill=self.watermark_config['color']
            )

            # Applica watermark all'immagine originale
            result = image.copy()
            result.paste(watermark_layer, (0, 0), watermark_layer)

            logger.debug("Watermark aggiunto")
            return result

        except Exception as e:
            logger.error(f"Errore nell'aggiunta watermark: {str(e)}")
            return image

    def add_discount_badge(self, image: Image.Image, discount_percent: int) -> Image.Image:
        """
        Aggiunge badge sconto circolare all'immagine

        Args:
            image (Image.Image): Immagine base
            discount_percent (int): Percentuale di sconto

        Returns:
            Image.Image: Immagine con badge sconto
        """
        try:
            if discount_percent < self.discount_badge_config['min_discount']:
                return image

            width, height = image.size

            # Calcola dimensioni badge
            diagonal = math.sqrt(width**2 + height**2)
            badge_size = int(diagonal * self.discount_badge_config['badge_size_ratio'])
            badge_size = max(60, min(badge_size, 150))  # Limiti ragionevoli

            # Crea layer per badge
            badge_layer = Image.new('RGBA', (width, height), (0, 0, 0, 0))
            draw = ImageDraw.Draw(badge_layer)

            # Posizione badge
            margin = 15
            position = self.discount_badge_config['position']

            if position == 'top_right':
                center_x = width - badge_size // 2 - margin
                center_y = badge_size // 2 + margin
            elif position == 'top_left':
                center_x = badge_size // 2 + margin
                center_y = badge_size // 2 + margin
            elif position == 'bottom_right':
                center_x = width - badge_size // 2 - margin
                center_y = height - badge_size // 2 - margin
            else:  # bottom_left
                center_x = badge_size // 2 + margin
                center_y = height - badge_size // 2 - margin

            # Coordinate badge circolare
            left = center_x - badge_size // 2
            top = center_y - badge_size // 2
            right = center_x + badge_size // 2
            bottom = center_y + badge_size // 2

            # Disegna cerchio con ombra
            shadow_offset = 3
            # Ombra
            draw.ellipse(
                [left + shadow_offset, top + shadow_offset, right + shadow_offset, bottom + shadow_offset],
                fill=(0, 0, 0, 80)
            )

            # Badge principale
            colors = self.discount_badge_config['colors']

            # Cerchio esterno (bordo)
            draw.ellipse([left-2, top-2, right+2, bottom+2], fill=colors['border'])
            # Cerchio interno (sfondo)
            draw.ellipse([left, top, right, bottom], fill=colors['background'])

            # Testo del badge
            font_size = int(badge_size * 0.25)
            font = self._get_font(font_size, bold=True)

            # Testo principale (percentuale)
            main_text = f"-{discount_percent}%"
            bbox = draw.textbbox((0, 0), main_text, font=font)
            main_text_width = bbox[2] - bbox[0]
            main_text_height = bbox[3] - bbox[1]

            main_x = center_x - main_text_width // 2
            main_y = center_y - main_text_height // 2 - int(badge_size * 0.05)

            # Testo secondario
            small_font_size = int(badge_size * 0.12)
            small_font = self._get_font(small_font_size)

            sub_text = "SCONTO"
            bbox = draw.textbbox((0, 0), sub_text, font=small_font)
            sub_text_width = bbox[2] - bbox[0]

            sub_x = center_x - sub_text_width // 2
            sub_y = main_y + main_text_height + int(badge_size * 0.02)

            # Disegna testi
            draw.text((main_x, main_y), main_text, font=font, fill=colors['text'])
            draw.text((sub_x, sub_y), sub_text, font=small_font, fill=colors['text'])

            # Applica badge all'immagine
            result = image.copy()
            result.paste(badge_layer, (0, 0), badge_layer)

            logger.debug(f"Badge sconto {discount_percent}% aggiunto")
            return result

        except Exception as e:
            logger.error(f"Errore nell'aggiunta badge: {str(e)}")
            return image

    def _get_font(self, size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
        """
        Ottiene font con fallback

        Args:
            size (int): Dimensione font
            bold (bool): Se usare grassetto

        Returns:
            ImageFont.FreeTypeFont: Font caricato
        """
        font_names = [
            "arial.ttf",
            "Arial.ttf",
            "calibri.ttf",
            "Calibri.ttf",
            "DejaVuSans.ttf",
            "LiberationSans-Regular.ttf"
        ]

        if bold:
            bold_fonts = [
                "arialbd.ttf",
                "Arial-Bold.ttf",
                "calibrib.ttf",
                "Calibri-Bold.ttf",
                "DejaVuSans-Bold.ttf",
                "LiberationSans-Bold.ttf"
            ]
            font_names = bold_fonts + font_names

        for font_name in font_names:
            try:
                return ImageFont.truetype(font_name, size)
            except (IOError, OSError):
                continue

        # Fallback al font di default
        try:
            return ImageFont.load_default()
        except:
            return ImageFont.load_default()

    def process_product_image(self, image_url: str, discount_percent: int = 0) -> Optional[BytesIO]:
        """
        Processa completamente un'immagine prodotto con tutti i miglioramenti

        Args:
            image_url (str): URL dell'immagine
            discount_percent (int): Percentuale di sconto per badge

        Returns:
            Optional[BytesIO]: Immagine processata come BytesIO o None se fallisce
        """
        try:
            # 1. Scarica immagine
            logger.debug(f"Processamento immagine: {image_url[:50]}...")
            image = self.download_image(image_url)

            if not image:
                logger.warning("Impossibile scaricare l'immagine")
                return None

            # 2. Migliora qualità
            image = self.enhance_image_quality(image)

            # 3. Ridimensiona se necessario
            image = self.resize_image(image)

            # 4. Aggiungi badge sconto se applicabile
            if discount_percent > 0:
                image = self.add_discount_badge(image, discount_percent)

            # 5. Aggiungi watermark
            image = self.add_watermark(image)

            # 6. Converti in BytesIO per Telegram
            output = BytesIO()
            image.save(
                output,
                format=self.output_config['format'],
                quality=self.output_config['quality'],
                optimize=True
            )
            output.seek(0)

            logger.info(f"Immagine processata con successo - Dimensioni finali: {image.size[0]}x{image.size[1]}")
            return output

        except Exception as e:
            logger.error(f"Errore nel processamento completo immagine: {str(e)}")
            return None

    def get_processing_stats(self) -> dict:
        """Restituisce statistiche sui processamenti"""
        return {
            'temp_dir': self.temp_dir,
            'watermark_enabled': True,
            'discount_badge_enabled': True,
            'enhancement_enabled': True,
            'max_output_size': f"{self.output_config['max_width']}x{self.output_config['max_height']}",
            'output_quality': self.output_config['quality']
        }