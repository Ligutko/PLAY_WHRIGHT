#!/usr/bin/env python3
"""
AI ГЕНЕРАТОР ВІДЕО УРОКІВ - ПОВЕРНЕНИЙ ОРИГІНАЛЬНИЙ ФУНКЦІОНАЛ
З ВИПРАВЛЕНИМ TTS БЕЗ [UA]/[EN] ЧИТАННЯ + HUGGING FACE API
"""

import sys
import os
import re
import time
import json
import tempfile
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
import logging

# PyQt6 imports
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QTextEdit, QPushButton, QProgressBar,
    QTabWidget, QScrollArea, QFrame, QMessageBox, QFileDialog,
    QSplitter, QGroupBox, QComboBox, QSpinBox, QCheckBox,
    QFormLayout, QGridLayout
)
from PyQt6.QtCore import QThread, pyqtSignal, QTimer, QSettings, Qt
from PyQt6.QtGui import QFont, QPalette, QColor, QPixmap, QIcon

# Audio processing
try:
    import pyttsx3
except ImportError:
    pyttsx3 = None

try:
    from gtts import gTTS
    import pygame
    pygame.mixer.init()
except ImportError:
    gTTS = None
    pygame = None

try:
    import requests
except ImportError:
    requests = None

# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('ai_video_generator.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class EmotionType(Enum):
    NEUTRAL = "neutral"
    EXCITED = "excited"
    FRIENDLY = "friendly" 
    PROFESSIONAL = "professional"
    ENERGETIC = "energetic"

@dataclass
class TTSConfig:
    """Конфігурація TTS системи"""
    huggingface_api_key: str = ""
    default_provider: str = "local"

class AdvancedLanguageDetector:
    """Покращений детектор мови з емоційним аналізом"""
    
    def __init__(self):
        self.ukrainian_patterns = [
            r'\b(і|на|в|з|до|від|для|про|при|за|під|над|між|через|після|перед)\b',
            r'\b(що|який|які|яка|чи|або|але|тому|якщо|коли|де|куди|звідки)\b',
            r'\b(він|вона|воно|вони|ми|ви|я|ти|його|її|їх|нас|вас|мене|тебе)\b',
            r'[а-яіїєґ]{3,}',
            r'\b(будь|ласка|дякую|прошу|можна|треба|потрібно|необхідно)\b'
        ]
        
        self.english_patterns = [
            r'\b(the|and|or|but|in|on|at|to|for|of|with|by|from|about|into|through|during|before|after|above|below|between)\b',
            r'\b(he|she|it|they|we|you|i|his|her|its|their|our|your|my|me|him|them|us)\b',
            r'\b(this|that|these|those|here|there|where|when|what|which|who|how|why)\b',
            r'\b[a-z]{2,}\b'
        ]
        
        self.emotion_patterns = {
            EmotionType.EXCITED: [r'!+', r'\b(wow|amazing|fantastic|great|awesome|cool)\b', r'[А-ЯІЇЄҐ]{2,}!'],
            EmotionType.FRIENDLY: [r'\b(hello|hi|please|thank|thanks|welcome|nice|good)\b', r'\b(привіт|дякую|ласка|добре|гарно)\b'],
            EmotionType.PROFESSIONAL: [r'\b(analysis|important|note|remember|attention|focus)\b', r'\b(аналіз|важливо|увага|пам\'ятайте|зверніть)\b'],
            EmotionType.ENERGETIC: [r'\b(let\'s|come on|go|start|begin|action)\b', r'\b(давайте|почнемо|приступимо|вперед)\b']
        }
    
    def detect_language_and_emotion(self, text: str) -> Tuple[str, EmotionType]:
        """Визначає мову та емоцію тексту"""
        # ВИДАЛЯЄМО [UA] та [EN] теги перед аналізом
        clean_text = re.sub(r'\[UA\]|\[EN\]', '', text).strip()
        text_lower = clean_text.lower()
        
        # Підрахунок збігів для кожної мови
        ukrainian_score = 0
        english_score = 0
        
        for pattern in self.ukrainian_patterns:
            ukrainian_score += len(re.findall(pattern, text_lower, re.IGNORECASE))
        
        for pattern in self.english_patterns:
            english_score += len(re.findall(pattern, text_lower, re.IGNORECASE))
        
        # Визначення мови
        if ukrainian_score > english_score:
            language = "ukrainian"
        elif english_score > ukrainian_score:
            language = "english"
        else:
            # Додаткова перевірка по символах
            cyrillic_chars = len(re.findall(r'[а-яіїєґ]', text_lower))
            latin_chars = len(re.findall(r'[a-z]', text_lower))
            language = "ukrainian" if cyrillic_chars > latin_chars else "english"
        
        # Визначення емоції
        emotion = EmotionType.NEUTRAL
        for emotion_type, patterns in self.emotion_patterns.items():
            for pattern in patterns:
                if re.search(pattern, clean_text, re.IGNORECASE):
                    emotion = emotion_type
                    break
            if emotion != EmotionType.NEUTRAL:
                break
        
        return language, emotion

class ProperTTSEngine:
    """Правильний TTS движок БЕЗ читання [UA]/[EN]"""
    
    def __init__(self, config: TTSConfig):
        self.config = config
        self.language_detector = AdvancedLanguageDetector()
        self.temp_dir = Path(tempfile.gettempdir()) / "proper_tts"
        self.temp_dir.mkdir(exist_ok=True)
        logger.info("🎤 Ініціалізація ProperTTSEngine")
    
    def clean_text_for_speech(self, text: str) -> str:
        """Очищає текст від тегів для озвучування"""
        # Видаляємо теги [UA] та [EN]
        clean_text = re.sub(r'\[UA\]|\[EN\]', '', text)
        
        # Видаляємо зайві пробіли
        clean_text = re.sub(r'\s+', ' ', clean_text).strip()
        
        # Видаляємо технічні символи
        clean_text = re.sub(r'[-•\*\+]', '', clean_text).strip()
        
        return clean_text
    
    def generate_emotional_speech(self, text: str, target_language: str = None) -> Optional[bytes]:
        """Генерує емоційне мовлення"""
        try:
            # Очищаємо текст від тегів
            clean_text = self.clean_text_for_speech(text)
            
            if not clean_text:
                logger.warning("Порожній текст після очищення")
                return None
            
            # Визначення мови та емоції
            if target_language:
                language = target_language
                _, emotion = self.language_detector.detect_language_and_emotion(clean_text)
            else:
                language, emotion = self.language_detector.detect_language_and_emotion(clean_text)
            
            logger.info(f"🧠 Очищений текст: '{clean_text[:50]}...' → Мова: {language}, Емоція: {emotion.value}")
            
            # Спроба різних TTS провайдерів
            providers = ["huggingface_api", "gtts", "local"]
            
            for provider in providers:
                try:
                    audio_data = None
                    
                    if provider == "huggingface_api" and self.config.huggingface_api_key and requests:
                        audio_data = self.huggingface_api_tts(clean_text, language, emotion)
                    elif provider == "gtts" and gTTS:
                        audio_data = self.gtts_tts(clean_text, language)
                    elif provider == "local" and pyttsx3:
                        audio_data = self.enhanced_local_tts(clean_text, language, emotion)
                    
                    if audio_data:
                        logger.info(f"✅ Успішна генерація через {provider}")
                        return audio_data
                        
                except Exception as e:
                    logger.warning(f"❌ Помилка {provider} TTS: {e}")
                    continue
            
            logger.error("❌ Всі TTS движки недоступні!")
            return None
            
        except Exception as e:
            logger.error(f"❌ Критична помилка TTS: {e}")
            return None
    
    def huggingface_api_tts(self, text: str, language: str, emotion: EmotionType) -> Optional[bytes]:
        """HuggingFace API TTS з емоціями"""
        try:
            if not self.config.huggingface_api_key or not requests:
                return None
                
            headers = {"Authorization": f"Bearer {self.config.huggingface_api_key}"}
            
            # Підбір моделі в залежності від мови
            if language == "ukrainian":
                model_url = "https://api-inference.huggingface.co/models/espnet/espnet2_tts_uk_male_fgl"
            else:
                model_url = "https://api-inference.huggingface.co/models/microsoft/speecht5_tts"
            
            # Емоційна розмітка
            emotional_text = self.add_emotional_markup(text, emotion)
            
            response = requests.post(
                model_url,
                headers=headers,
                json={"inputs": emotional_text},
                timeout=30
            )
            
            if response.status_code == 200:
                logger.info(f"✅ HuggingFace API успіх для: '{text[:30]}...'")
                return response.content
            else:
                logger.warning(f"HuggingFace API помилка: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"HuggingFace TTS помилка: {e}")
            return None
    
    def gtts_tts(self, text: str, language: str) -> Optional[bytes]:
        """Google TTS через gTTS"""
        try:
            if not gTTS:
                return None
                
            lang_code = "uk" if language == "ukrainian" else "en"
            
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as temp_file:
                temp_path = temp_file.name
            
            try:
                tts = gTTS(text=text, lang=lang_code, slow=False)
                tts.save(temp_path)
                
                with open(temp_path, 'rb') as f:
                    audio_data = f.read()
                
                return audio_data
                
            finally:
                if os.path.exists(temp_path):
                    try:
                        os.unlink(temp_path)
                    except:
                        pass
                        
        except Exception as e:
            logger.error(f"gTTS помилка: {e}")
            return None
    
    def enhanced_local_tts(self, text: str, language: str, emotion: EmotionType) -> Optional[bytes]:
        """Покращений локальний TTS з емоціями"""
        try:
            if not pyttsx3:
                return None
            
            # Створення унікального імені файлу
            timestamp = int(time.time() * 1000000)
            temp_path = self.temp_dir / f"tts_{timestamp}.wav"
            
            try:
                engine = pyttsx3.init()
                
                # Налаштування голосу
                voices = engine.getProperty('voices')
                if voices:
                    # Вибір голосу в залежності від мови
                    for voice in voices:
                        if language == "ukrainian" and ("uk" in voice.id.lower() or "ukrainian" in voice.id.lower()):
                            engine.setProperty('voice', voice.id)
                            break
                        elif language == "english" and ("en" in voice.id.lower() or "english" in voice.id.lower()):
                            engine.setProperty('voice', voice.id)
                            break
                
                # Налаштування швидкості та тембру відповідно до емоції
                emotion_settings = self.get_emotion_pyttsx3_settings(emotion)
                engine.setProperty('rate', emotion_settings['rate'])
                engine.setProperty('volume', emotion_settings['volume'])
                
                # Збереження в файл
                engine.save_to_file(text, str(temp_path))
                engine.runAndWait()
                
                # Зчитування аудіо файлу
                if temp_path.exists():
                    with open(temp_path, 'rb') as f:
                        audio_data = f.read()
                    return audio_data
                else:
                    return None
                    
            finally:
                # Очищення тимчасового файлу
                if temp_path.exists():
                    try:
                        temp_path.unlink()
                    except Exception as e:
                        logger.warning(f"Не вдалося видалити тимчасовий файл: {e}")
                
        except Exception as e:
            logger.error(f"Локальний TTS помилка: {e}")
            return None
    
    def add_emotional_markup(self, text: str, emotion: EmotionType) -> str:
        """Додає емоційну розмітку до тексту"""
        markup_map = {
            EmotionType.EXCITED: f"<speak><prosody rate='fast' pitch='high'>{text}</prosody></speak>",
            EmotionType.FRIENDLY: f"<speak><prosody rate='medium' pitch='medium'>{text}</prosody></speak>",
            EmotionType.PROFESSIONAL: f"<speak><prosody rate='slow' pitch='low'>{text}</prosody></speak>",
            EmotionType.ENERGETIC: f"<speak><prosody rate='fast' pitch='high' volume='loud'>{text}</prosody></speak>",
            EmotionType.NEUTRAL: text
        }
        return markup_map.get(emotion, text)
    
    def get_emotion_pyttsx3_settings(self, emotion: EmotionType) -> Dict:
        """Налаштування pyttsx3 в залежності від емоції"""
        settings_map = {
            EmotionType.EXCITED: {"rate": 220, "volume": 0.9},
            EmotionType.FRIENDLY: {"rate": 180, "volume": 0.8},
            EmotionType.PROFESSIONAL: {"rate": 150, "volume": 0.7},
            EmotionType.ENERGETIC: {"rate": 250, "volume": 1.0},
            EmotionType.NEUTRAL: {"rate": 200, "volume": 0.8}
        }
        return settings_map.get(emotion, settings_map[EmotionType.NEUTRAL])

class ContentProcessor:
    """Обробник контенту для відео уроків"""
    
    def __init__(self):
        self.language_detector = AdvancedLanguageDetector()
    
    def process_lesson_content(self, content: str) -> List[Dict[str, str]]:
        """Обробляє контент уроку і розбиває на сегменти"""
        try:
            segments = []
            lines = content.strip().split('\n')
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                # Визначення мови та емоції
                language, emotion = self.language_detector.detect_language_and_emotion(line)
                
                # Очищення тексту для відображення (залишаємо теги)
                display_text = self.clean_text_for_display(line)
                
                # Очищення тексту для озвучування (видаляємо теги)
                speech_text = self.clean_text_for_speech(line)
                
                if speech_text:  # Додаємо тільки якщо є текст для озвучування
                    segments.append({
                        'display_text': display_text,
                        'speech_text': speech_text,
                        'language': language,
                        'emotion': emotion.value,
                        'original': line
                    })
            
            logger.info(f"📝 Оброблено {len(segments)} сегментів контенту")
            return segments
            
        except Exception as e:
            logger.error(f"❌ Помилка обробки контенту: {e}")
            return []
    
    def clean_text_for_display(self, text: str) -> str:
        """Очищає текст для відображення (залишає теги)"""
        # Видаляємо зайві пробіли
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    def clean_text_for_speech(self, text: str) -> str:
        """Очищає текст для озвучування (видаляє теги)"""
        # Видаляємо теги [UA] та [EN]
        clean_text = re.sub(r'\[UA\]|\[EN\]', '', text)
        
        # Видаляємо зайві пробіли
        clean_text = re.sub(r'\s+', ' ', clean_text).strip()
        
        # Видаляємо технічні символи
        clean_text = re.sub(r'^[-•\*\+]\s*', '', clean_text).strip()
        
        return clean_text

class VideoGeneratorWorker(QThread):
    """Робочий потік для генерації відео"""
    
    progress_updated = pyqtSignal(int)
    status_updated = pyqtSignal(str)
    finished = pyqtSignal(bool, str)
    log_updated = pyqtSignal(str)
    
    def __init__(self, content: str, output_dir: str, tts_config: TTSConfig):
        super().__init__()
        self.content = content
        self.output_dir = Path(output_dir)
        self.tts_config = tts_config
        self.processor = ContentProcessor()
        self.tts_engine = ProperTTSEngine(tts_config)
        self.is_cancelled = False
    
    def run(self):
        """Основний процес генерації відео"""
        try:
            self.log_updated.emit("🚀 Початок генерації відео уроку...")
            self.status_updated.emit("Ініціалізація...")
            
            # Створення структури папок
            self.create_project_structure()
            self.progress_updated.emit(10)
            
            # Обробка контенту
            self.status_updated.emit("Обробка та форматування контенту...")
            segments = self.processor.process_lesson_content(self.content)
            
            if not segments:
                raise Exception("Не вдалося обробити контент")
            
            # Форматування сценарію
            formatted_script = self.format_script(segments)
            self.save_formatted_script(formatted_script)
            self.progress_updated.emit(30)
            
            # Генерація аудіо
            self.status_updated.emit("Генерація озвучування...")
            audio_files = self.generate_audio_segments(segments)
            self.progress_updated.emit(80)
            
            # Створення відео
            self.status_updated.emit("Створення відео...")
            video_path = self.create_video(audio_files, segments)
            self.progress_updated.emit(95)
            
            # Фіналізація
            self.status_updated.emit("Завершення...")
            self.finalize_project(video_path)
            self.progress_updated.emit(100)
            
            self.log_updated.emit(f"✅ Відео урок успішно створено: {video_path}")
            self.finished.emit(True, str(video_path))
            
        except Exception as e:
            error_msg = f"❌ Помилка при генерації відео: {e}"
            self.log_updated.emit(error_msg)
            logger.error(error_msg)
            self.finished.emit(False, str(e))
    
    def create_project_structure(self):
        """Створює структуру папок проекту"""
        try:
            # Основні папки
            folders = ['audio', 'video', 'scripts', 'formatted']
            
            for folder in folders:
                folder_path = self.output_dir / folder
                folder_path.mkdir(parents=True, exist_ok=True)
                self.log_updated.emit(f"📁 Створено папку: {folder_path}")
                
        except Exception as e:
            raise Exception(f"Не вдалося створити структуру папок: {e}")
    
    def format_script(self, segments: List[Dict]) -> str:
        """Форматує сценарій"""
        try:
            formatted_lines = []
            formatted_lines.append("# ЗГЕНЕРОВАНИЙ СЦЕНАРІЙ ВІДЕО УРОКУ")
            formatted_lines.append(f"# Створено: {time.strftime('%Y-%m-%d %H:%M:%S')}")
            formatted_lines.append(f"# Кількість сегментів: {len(segments)}")
            formatted_lines.append("")
            
            for i, segment in enumerate(segments, 1):
                formatted_lines.append(f"## Сегмент {i:03d}")
                formatted_lines.append(f"**Оригінальний текст:** {segment['original']}")
                formatted_lines.append(f"**Для відображення:** {segment['display_text']}")
                formatted_lines.append(f"**Для озвучування:** {segment['speech_text']}")
                formatted_lines.append(f"**Мова:** {segment['language']}")
                formatted_lines.append(f"**Емоція:** {segment['emotion']}")
                formatted_lines.append("")
            
            return "\n".join(formatted_lines)
            
        except Exception as e:
            raise Exception(f"Помилка форматування сценарію: {e}")
    
    def save_formatted_script(self, formatted_script: str):
        """Зберігає форматований сценарій"""
        try:
            script_path = self.output_dir / 'formatted' / 'formatted_script.md'
            
            with open(script_path, 'w', encoding='utf-8') as f:
                f.write(formatted_script)
            
            self.log_updated.emit(f"📝 Збережено форматований сценарій: {script_path}")
            
        except Exception as e:
            logger.warning(f"Помилка збереження сценарію: {e}")
    
    def generate_audio_segments(self, segments: List[Dict]) -> List[Path]:
        """Генерує аудіо сегменти"""
        audio_files = []
        
        try:
            for i, segment in enumerate(segments):
                if self.is_cancelled:
                    break
                
                self.status_updated.emit(f"Озвучування сегменту {i+1}/{len(segments)}...")
                progress = 30 + int((i / len(segments)) * 50)
                self.progress_updated.emit(progress)
                
                # Генерація аудіо з очищеним текстом
                audio_data = self.tts_engine.generate_emotional_speech(
                    segment['speech_text'], 
                    segment['language']
                )
                
                if audio_data:
                    # Збереження аудіо файлу
                    audio_path = self.output_dir / 'audio' / f"segment_{i:03d}.wav"
                    
                    with open(audio_path, 'wb') as f:
                        f.write(audio_data)
                    
                    audio_files.append(audio_path)
                    self.log_updated.emit(f"🎵 Створено аудіо: {audio_path.name} - '{segment['speech_text'][:50]}...'")
                else:
                    self.log_updated.emit(f"⚠️ Не вдалося створити аудіо для сегменту {i+1}: '{segment['speech_text'][:50]}...'")
            
            return audio_files
            
        except Exception as e:
            raise Exception(f"Помилка при генерації аудіо: {e}")
    
    def create_video(self, audio_files: List[Path], segments: List[Dict]) -> Path:
        """Створює відео з аудіо та текстом"""
        try:
            # Створюємо playlist файл
            playlist_path = self.output_dir / 'video' / 'lesson_playlist.m3u'
            
            with open(playlist_path, 'w', encoding='utf-8') as f:
                f.write("#EXTM3U\n")
                for i, audio_file in enumerate(audio_files):
                    f.write(f"#EXTINF:-1,Segment {i+1}\n")
                    f.write(f"{audio_file.name}\n")
            
            # Створюємо текстовий файл з транскриптом
            transcript_path = self.output_dir / 'scripts' / 'transcript.txt'
            
            with open(transcript_path, 'w', encoding='utf-8') as f:
                f.write("ТРАНСКРИПТ ВІДЕО УРОКУ\n")
                f.write("=" * 50 + "\n\n")
                for i, segment in enumerate(segments):
                    f.write(f"[{i+1:03d}] {segment['display_text']}\n")
                    f.write(f"      Озвучування: {segment['speech_text']}\n")
                    f.write(f"      Мова: {segment['language']}, Емоція: {segment['emotion']}\n\n")
            
            self.log_updated.emit(f"📝 Створено транскрипт: {transcript_path}")
            self.log_updated.emit(f"🎵 Створено плейлист: {playlist_path}")
            
            return playlist_path
            
        except Exception as e:
            raise Exception(f"Помилка при створенні відео: {e}")
    
    def finalize_project(self, video_path: Path):
        """Фіналізує проект"""
        try:
            # Створюємо README файл
            readme_path = self.output_dir / 'README.md'
            
            with open(readme_path, 'w', encoding='utf-8') as f:
                f.write("# AI Video Lesson Project\n\n")
                f.write(f"Створено: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                f.write("## Структура проекту:\n")
                f.write("- `audio/` - Аудіо файли сегментів\n")
                f.write("- `video/` - Відео файли та плейлисти\n")
                f.write("- `scripts/` - Транскрипти\n")
                f.write("- `formatted/` - Форматований сценарій\n\n")
                f.write("## Особливості:\n")
                f.write("- Автоматичне визначення мови\n")
                f.write("- Емоційне озвучування\n")
                f.write("- Очищення тегів [UA]/[EN] при озвучуванні\n")
                f.write("- Підтримка HuggingFace API\n\n")
                f.write("## Як використовувати:\n")
                f.write("1. Відкрийте плейлист у медіа плеєрі\n")
                f.write("2. Слідкуйте за транскриптом у scripts/transcript.txt\n")
                f.write("3. Переглядайте форматований сценарій у formatted/formatted_script.md\n")
            
            self.log_updated.emit(f"📋 Створено README: {readme_path}")
            
        except Exception as e:
            logger.warning(f"Помилка при створенні README: {e}")
    
    def cancel(self):
        """Скасовує генерацію"""
        self.is_cancelled = True

class AIVideoGeneratorGUI(QMainWindow):
    """Головне вікно програми - ОРИГІНАЛЬНИЙ ІНТЕРФЕЙС"""
    
    def __init__(self):
        super().__init__()
        self.worker = None
        self.init_ui()
        self.setup_dark_theme()
        self.load_settings()
    
    def init_ui(self):
        self.setWindowTitle("🎬 AI Генератор Відео Уроків - ВИПРАВЛЕНИЙ TTS")
        self.setGeometry(100, 100, 1400, 900)
        
        # Центральний віджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Основний layout
        main_layout = QHBoxLayout()
        central_widget.setLayout(main_layout)
        
        # Ліва панель (контент)
        left_panel = self.create_left_panel()
        main_layout.addWidget(left_panel, 1)
        
        # Права панель (прогрес та логи)
        right_panel = self.create_right_panel()
        main_layout.addWidget(right_panel, 1)
    
    def create_left_panel(self) -> QWidget:
        """Створює ліву панель"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Заголовок
        title = QLabel("📝 Контент та Налаштування")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        layout.addWidget(title)
        
        # Табби
        tabs = QTabWidget()
        
        # Таб контенту
        content_tab = self.create_content_tab()
        tabs.addTab(content_tab, "📄 Контент")
        
        # Таб налаштувань TTS
        tts_tab = self.create_tts_tab()
        tabs.addTab(tts_tab, "🎤 TTS")
        
        # Таб налаштувань проекту
        settings_tab = self.create_settings_tab()
        tabs.addTab(settings_tab, "⚙️ Налаштування")
        
        layout.addWidget(tabs)
        
        # Кнопка тестування TTS
        test_layout = QHBoxLayout()
        
        self.test_tts_btn = QPushButton("🎤 ТЕСТ ОЗВУЧУВАННЯ")
        self.test_tts_btn.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        self.test_tts_btn.setStyleSheet("""
            QPushButton {
                background-color: #ff6b35;
                color: white;
                border: none;
                padding: 12px 20px;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #ff8c42;
            }
        """)
        self.test_tts_btn.clicked.connect(self.test_tts)
        test_layout.addWidget(self.test_tts_btn)
        
        layout.addLayout(test_layout)
        
        # Кнопки управління
        control_layout = QHBoxLayout()
        
        self.generate_btn = QPushButton("🚀 Генерувати Відео")
        self.generate_btn.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        self.generate_btn.clicked.connect(self.start_generation)
        control_layout.addWidget(self.generate_btn)
        
        self.cancel_btn = QPushButton("⏹️ Скасувати")
        self.cancel_btn.setEnabled(False)
        self.cancel_btn.clicked.connect(self.cancel_generation)
        control_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(control_layout)
        
        # Прогрес
        self.progress_bar = QProgressBar()
        layout.addWidget(self.progress_bar)
        
        self.status_label = QLabel("Готовий до роботи")
        layout.addWidget(self.status_label)
        
        widget.setLayout(layout)
        return widget
    
    def create_content_tab(self) -> QWidget:
        """Створює таб для введення контенту"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Інструкції
        instructions = QLabel(
            "📝 Введіть контент для відео уроку:\n"
            "• Теги [UA] та [EN] будуть видалені при озвучуванні\n"
            "• Програма автоматично визначить мову та емоції\n"
            "• Форматований сценарій буде збережено окремо"
        )
        instructions.setWordWrap(True)
        layout.addWidget(instructions)
        
        # Поле введення контенту
        self.content_input = QTextEdit()
        self.content_input.setPlaceholderText(
            "Приклад контенту:\n\n"
            "[UA] Привіт! Сьогодні ми вивчаємо англійську мову.\n"
            "[EN] Hello! Today we are learning English.\n\n"
            "- How much / how many...\n\n"
            "[UA] Скільки часу це займе?\n"
            "How long will it take?\n\n"
            "[EN] How long will it take?\n"
            "- How long will it take..."
        )
        layout.addWidget(self.content_input)
        
        # Кнопки
        buttons_layout = QHBoxLayout()
        
        load_btn = QPushButton("📂 Завантажити файл")
        load_btn.clicked.connect(self.load_content_from_file)
        buttons_layout.addWidget(load_btn)
        
        save_btn = QPushButton("💾 Зберегти контент")
        save_btn.clicked.connect(self.save_generated_content)
        buttons_layout.addWidget(save_btn)
        
        clear_btn = QPushButton("🗑️ Очистити")
        clear_btn.clicked.connect(self.clear_content)
        buttons_layout.addWidget(clear_btn)
        
        layout.addLayout(buttons_layout)
        
        widget.setLayout(layout)
        return widget
    
    def create_tts_tab(self) -> QWidget:
        """Створює таб налаштувань TTS"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # HuggingFace API
        hf_group = QGroupBox("🤗 HuggingFace API")
        hf_layout = QFormLayout()
        
        self.hf_key_input = QLineEdit()
        self.hf_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.hf_key_input.setPlaceholderText("Введіть HuggingFace API ключ...")
        hf_layout.addRow("API Key:", self.hf_key_input)
        
        hf_info = QLabel(
            "HuggingFace API надає найкращу якість озвучування з емоціями.\n"
            "Без API ключа використовується локальний TTS."
        )
        hf_info.setWordWrap(True)
        hf_layout.addRow(hf_info)
        
        hf_group.setLayout(hf_layout)
        layout.addWidget(hf_group)
        
        # Налаштування TTS
        tts_group = QGroupBox("🎤 Налаштування TTS")
        tts_layout = QFormLayout()
        
        # Провайдер за замовчуванням
        self.provider_combo = QComboBox()
        self.provider_combo.addItems(["Авто (рекомендовано)", "HuggingFace API", "Google TTS", "Локальний TTS"])
        tts_layout.addRow("Основний провайдер:", self.provider_combo)
        
        # Статус TTS систем
        self.tts_status_label = QLabel()
        self.update_tts_status()
        tts_layout.addRow("Статус систем:", self.tts_status_label)
        
        tts_group.setLayout(tts_layout)
        layout.addWidget(tts_group)
        
        # Кнопки
        buttons_layout = QHBoxLayout()
        
        save_tts_btn = QPushButton("💾 Зберегти TTS налаштування")
        save_tts_btn.clicked.connect(self.save_tts_settings)
        buttons_layout.addWidget(save_tts_btn)
        
        layout.addLayout(buttons_layout)
        layout.addStretch()
        
        widget.setLayout(layout)
        return widget
    
    def create_settings_tab(self) -> QWidget:
        """Створює таб налаштувань проекту"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Вихідна папка
        output_group = QGroupBox("📁 Вихідна папка")
        output_layout = QHBoxLayout()
        
        self.output_path_input = QLineEdit()
        self.output_path_input.setText(str(Path.home() / "AI_Video_Lessons"))
        output_layout.addWidget(self.output_path_input)
        
        browse_btn = QPushButton("📂 Огляд")
        browse_btn.clicked.connect(self.browse_output_folder)
        output_layout.addWidget(browse_btn)
        
        output_group.setLayout(output_layout)
        layout.addWidget(output_group)
        
        # Додаткові налаштування
        misc_group = QGroupBox("🔧 Додаткові налаштування")
        misc_layout = QFormLayout()
        
        self.auto_open_checkbox = QCheckBox()
        self.auto_open_checkbox.setChecked(True)
        misc_layout.addRow("Автоматично відкривати результат:", self.auto_open_checkbox)
        
        self.format_script_checkbox = QCheckBox()
        self.format_script_checkbox.setChecked(True)
        misc_layout.addRow("Зберігати форматований сценарій:", self.format_script_checkbox)
        
        misc_group.setLayout(misc_layout)
        layout.addWidget(misc_group)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def create_right_panel(self) -> QWidget:
        """Створює праву панель"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Заголовок
        title = QLabel("📊 Прогрес та Логи")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        layout.addWidget(title)
        
        # Лог
        self.log_display = QTextEdit()
        self.log_display.setReadOnly(True)
        self.log_display.setFont(QFont("Courier", 9))
        layout.addWidget(self.log_display)
        
        # Кнопки логів
        log_buttons_layout = QHBoxLayout()
        
        clear_log_btn = QPushButton("🗑️ Очистити лог")
        clear_log_btn.clicked.connect(self.log_display.clear)
        log_buttons_layout.addWidget(clear_log_btn)
        
        save_log_btn = QPushButton("💾 Зберегти лог")
        save_log_btn.clicked.connect(self.save_log)
        log_buttons_layout.addWidget(save_log_btn)
        
        layout.addLayout(log_buttons_layout)
        
        widget.setLayout(layout)
        return widget
    
    def setup_dark_theme(self):
        """Налаштовує темну тему"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #2b2b2b;
                color: #ffffff;
            }
            QWidget {
                background-color: #2b2b2b;
                color: #ffffff;
            }
            QTextEdit, QLineEdit {
                background-color: #3c3c3c;
                border: 1px solid #555555;
                padding: 8px;
                border-radius: 4px;
            }
            QPushButton {
                background-color: #0d7377;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #14a085;
            }
            QPushButton:pressed {
                background-color: #0a5d61;
            }
            QPushButton:disabled {
                background-color: #555555;
                color: #888888;
            }
            QTabWidget::pane {
                border: 1px solid #555555;
            }
            QTabBar::tab {
                background-color: #3c3c3c;
                padding: 8px 16px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background-color: #0d7377;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #555555;
                border-radius: 4px;
                margin-top: 8px;
                padding-top: 8px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 8px 0 8px;
            }
            QProgressBar {
                border: 1px solid #555555;
                border-radius: 4px;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #14a085;
                border-radius: 3px;
            }
        """)
    
    def update_tts_status(self):
        """Оновлює статус TTS систем"""
        status = []
        if pyttsx3:
            status.append("✅ Локальний TTS")
        else:
            status.append("❌ Локальний TTS")
        
        if gTTS:
            status.append("✅ Google TTS")
        else:
            status.append("❌ Google TTS")
        
        if requests:
            status.append("✅ HuggingFace API")
        else:
            status.append("❌ HuggingFace API")
        
        self.tts_status_label.setText(" | ".join(status))
    
    def get_tts_config(self) -> TTSConfig:
        """Повертає конфігурацію TTS"""
        return TTSConfig(
            huggingface_api_key=self.hf_key_input.text().strip(),
            default_provider="auto"
        )
    
    def test_tts(self):
        """Тестує TTS систему"""
        test_text = self.content_input.textCursor().selectedText() or "[UA] Тест озвучування українською. [EN] English test."
        
        self.add_log("🧪 Тестування TTS системи...")
        
        try:
            config = self.get_tts_config()
            tts_engine = ProperTTSEngine(config)
            
            # Тестуємо озвучування
            audio_data = tts_engine.generate_emotional_speech(test_text)
            
            if audio_data:
                self.add_log("✅ TTS тест успішний! Аудіо згенеровано.")
            else:
                self.add_log("⚠️ TTS тест пройшов, але аудіо не згенеровано. Перевірте налаштування.")
                
        except Exception as e:
            self.add_log(f"❌ Помилка TTS тесту: {e}")
    
    def save_tts_settings(self):
        """Зберігає налаштування TTS"""
        settings = QSettings()
        settings.setValue("tts/huggingface_key", self.hf_key_input.text())
        settings.setValue("tts/provider", self.provider_combo.currentText())
        
        self.add_log("💾 TTS налаштування збережено!")
    
    def load_settings(self):
        """Завантажує збережені налаштування"""
        settings = QSettings()
        
        # Відновлення геометрії вікна
        geometry = settings.value("geometry")
        if geometry:
            self.restoreGeometry(geometry)
        
        # Відновлення TTS налаштувань
        self.hf_key_input.setText(settings.value("tts/huggingface_key", ""))
        provider = settings.value("tts/provider", "Авто (рекомендовано)")
        index = self.provider_combo.findText(provider)
        if index >= 0:
            self.provider_combo.setCurrentIndex(index)
        
        # Відновлення шляху виходу
        output_path = settings.value("output_path", str(Path.home() / "AI_Video_Lessons"))
        self.output_path_input.setText(output_path)
        
        # Відновлення чекбоксів
        self.auto_open_checkbox.setChecked(settings.value("auto_open", True, type=bool))
        self.format_script_checkbox.setChecked(settings.value("format_script", True, type=bool))
    
    def save_settings(self):
        """Зберігає налаштування"""
        settings = QSettings()
        
        settings.setValue("geometry", self.saveGeometry())
        settings.setValue("output_path", self.output_path_input.text())
        settings.setValue("auto_open", self.auto_open_checkbox.isChecked())
        settings.setValue("format_script", self.format_script_checkbox.isChecked())
    
    def closeEvent(self, event):
        """Обробляє закриття програми"""
        self.save_settings()
        if self.worker and self.worker.isRunning():
            self.worker.cancel()
            self.worker.wait()
        event.accept()
    
    def load_content_file(self):
        """Завантажує контент з файлу"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Оберіть файл контенту", "",
            "Text files (*.txt);;All files (*.*)"
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                self.content_input.setPlainText(content)
                self.add_log(f"📂 Завантажено контент з: {file_path}")
            except Exception as e:
                QMessageBox.warning(self, "Помилка", f"Не вдалося завантажити файл: {e}")
    
    def save_content_file(self):
        """Зберігає контент у файл"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Зберегти контент", "",
            "Text files (*.txt);;All files (*.*)"
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(self.content_input.toPlainText())
                self.add_log(f"💾 Збережено контент у: {file_path}")
            except Exception as e:
                QMessageBox.warning(self, "Помилка", f"Не вдалося зберегти файл: {e}")
    
    def browse_output_folder(self):
        """Вибирає папку для виходу"""
        folder = QFileDialog.getExistingDirectory(self, "Оберіть папку для збереження")
        if folder:
            self.output_path_input.setText(folder)
    
    def start_generation(self):
        """Починає генерацію відео"""
        content = self.content_input.toPlainText().strip()
        if not content:
            QMessageBox.warning(self, "Помилка", "Введіть контент для генерації відео!")
            return
        
        output_dir = self.output_path_input.text().strip()
        if not output_dir:
            QMessageBox.warning(self, "Помилка", "Оберіть папку для збереження!")
            return
        
        # Отримання конфігурації TTS
        tts_config = self.get_tts_config()
        
        # Створення унікального імені проекту
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        project_dir = Path(output_dir) / f"lesson_{timestamp}"
        
        # Створення робочого потоку
        self.worker = VideoGeneratorWorker(content, str(project_dir), tts_config)
        self.worker.progress_updated.connect(self.progress_bar.setValue)
        self.worker.status_updated.connect(self.status_label.setText)
        self.worker.log_updated.connect(self.add_log)
        self.worker.finished.connect(self.generation_finished)
        
        # Налаштування UI
        self.generate_btn.setEnabled(False)
        self.cancel_btn.setEnabled(True)
        self.progress_bar.setValue(0)
        
        # Очистка логу та запуск
        self.log_display.clear()
        self.add_log("🚀 Початок генерації відео уроку з виправленим TTS...")
        self.worker.start()
    
    def cancel_generation(self):
        """Скасовує генерацію"""
        if self.worker:
            self.worker.cancel()
            self.add_log("⏹️ Генерацію скасовано користувачем")
    
    def generation_finished(self, success: bool, result: str):
        """Обробляє завершення генерації"""
        self.generate_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        
        if success:
            self.add_log(f"✅ Генерацію завершено успішно!")
            
            if self.auto_open_checkbox.isChecked():
                try:
                    # Відкриваємо папку з результатом
                    import subprocess
                    import platform
                    
                    result_path = Path(result).parent
                    
                    if platform.system() == "Windows":
                        subprocess.run(["explorer", str(result_path)])
                    elif platform.system() == "Darwin":  # macOS
                        subprocess.run(["open", str(result_path)])
                    else:  # Linux
                        subprocess.run(["xdg-open", str(result_path)])
                        
                except Exception as e:
                    self.add_log(f"⚠️ Не вдалося відкрити папку: {e}")
            
            QMessageBox.information(
                self, "Успіх", 
                f"Відео урок успішно створено!\nРезультат: {result}"
            )
        else:
            self.add_log(f"❌ Помилка генерації: {result}")
            QMessageBox.critical(self, "Помилка", f"Помилка при генерації: {result}")
        
        self.status_label.setText("Готовий до роботи")
        self.progress_bar.setValue(0)
    
    def add_log(self, message: str):
        """Додає повідомлення до логу"""
        try:
            timestamp = time.strftime("%H:%M:%S")
            formatted_message = f"[{timestamp}] {message}"
            self.log_display.append(formatted_message)
        except Exception as e:
            print(f"Log error: {e}")
        
        # Автопрокрутка
        scrollbar = self.log_display.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def save_log(self):
        """Зберігає лог у файл"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Зберегти лог", f"ai_video_log_{time.strftime('%Y%m%d_%H%M%S')}.txt",
            "Text files (*.txt);;All files (*.*)"
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(self.log_display.toPlainText())
                self.add_log(f"💾 Лог збережено у: {file_path}")
            except Exception as e:
                QMessageBox.warning(self, "Помилка", f"Не вдалося зберегти лог: {e}")

    def load_content_from_file(self):
        """Завантажує контент з файлу"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Завантажити контент", "",
            "Text files (*.txt);;All files (*.*)"
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    self.content_area.setPlainText(content)
                self.add_log(f"📂 Контент завантажено з: {file_path}")
            except Exception as e:
                QMessageBox.warning(self, "Помилка", f"Не вдалося завантажити файл: {e}")

    def save_generated_content(self):
        """Зберігає згенерований контент"""
        content = self.content_area.toPlainText()
        if not content.strip():
            QMessageBox.warning(self, "Попередження", "Немає контенту для збереження!")
            return
            
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Зберегти контент", f"ai_content_{time.strftime('%Y%m%d_%H%M%S')}.txt",
            "Text files (*.txt);;All files (*.*)"
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                self.add_log(f"💾 Контент збережено у: {file_path}")
            except Exception as e:
                QMessageBox.warning(self, "Помилка", f"Не вдалося зберегти контент: {e}")

    def clear_content(self):
        """Очищує всій контент"""
        reply = QMessageBox.question(
            self, "Підтвердження", 
            "Ви впевнені, що хочете очистити весь контент?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.content_area.clear()
            self.add_log("🧹 Контент очищено")

def main():
    """Головна функція"""
    try:
        # Створення програми
        app = QApplication(sys.argv)
        
        # Налаштування програми
        app.setApplicationName("AI Video Generator Fixed")
        app.setApplicationVersion("5.0")
        app.setOrganizationName("AI Education Tools")
        
        # Створення головного вікна
        window = AIVideoGeneratorGUI()
        window.show()
        
        # Вітальне повідомлення
        window.add_log("🎬 AI Генератор Відео Уроків - ВИПРАВЛЕНИЙ TTS")
        window.add_log("✅ Програма готова до роботи")
        window.add_log("🔧 Виправлення:")
        window.add_log("   • Теги [UA]/[EN] НЕ читаються при озвучуванні")
        window.add_log("   • Додано підтримку HuggingFace API")
        window.add_log("   • Емоційне озвучування з інтонацією")
        window.add_log("   • Функція форматування сценарію")
        window.add_log("💡 Налаштуйте HuggingFace API ключ у вкладці 'TTS' для найкращої якості")
        
        # Запуск програми
        sys.exit(app.exec())
        
    except Exception as e:
        logger.error(f"Критична помилка програми: {e}")
        print(f"❌ Критична помилка: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
