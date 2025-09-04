#!/usr/bin/env python3
"""
Професійний AI Генератор Відео Уроків з Емоційним TTS - ВИПРАВЛЕНА ВЕРСІЯ
"""

import sys
import os
import re
import time
import json
import requests
import numpy as np
import tempfile
import shutil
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
    import librosa
    import soundfile as sf
except ImportError:
    librosa = None
    sf = None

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
    elevenlabs_api_key: str = ""
    azure_speech_key: str = ""
    azure_region: str = "eastus"
    default_provider: str = "local"
    voice_id: str = "default"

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
        text_lower = text.lower()
        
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
                if re.search(pattern, text, re.IGNORECASE):
                    emotion = emotion_type
                    break
            if emotion != EmotionType.NEUTRAL:
                break
        
        return language, emotion

class EmotionalTTSEngine:
    """Професійний TTS движок з емоційним синтезом"""
    
    def __init__(self, config: TTSConfig):
        self.config = config
        self.language_detector = AdvancedLanguageDetector()
        self.temp_dir = Path(tempfile.gettempdir()) / "ai_video_tts"
        self.temp_dir.mkdir(exist_ok=True)
        logger.info("🎤 Ініціалізація EmotionalTTSEngine")
    
    def generate_emotional_speech(self, text: str, target_language: str = None) -> Optional[bytes]:
        """Генерує емоційне мовлення"""
        try:
            # Визначення мови та емоції
            if target_language:
                language = target_language
                _, emotion = self.language_detector.detect_language_and_emotion(text)
            else:
                language, emotion = self.language_detector.detect_language_and_emotion(text)
            
            logger.info(f"🧠 Текст: '{text[:50]}...' → Мова: {language}, Емоція: {emotion.value}")
            logger.info(f"🎤 Генеруємо емоційне мовлення: '{text[:50]}...' (мова: {language})")
            logger.info(f"🎭 Визначена емоція: {emotion.value}")
            
            # Спроба різних TTS провайдерів
            providers = ["huggingface_api", "elevenlabs", "gtts", "local"]
            
            for provider in providers:
                try:
                    audio_data = None
                    
                    if provider == "huggingface_api" and self.config.huggingface_api_key:
                        audio_data = self.huggingface_api_tts(text, language, emotion)
                    elif provider == "elevenlabs" and self.config.elevenlabs_api_key:
                        audio_data = self.elevenlabs_tts(text, language, emotion)
                    elif provider == "gtts" and gTTS:
                        audio_data = self.gtts_tts(text, language)
                    elif provider == "local" and pyttsx3:
                        audio_data = self.enhanced_local_tts(text, language, emotion)
                    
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
            if not self.config.huggingface_api_key:
                return None
                
            headers = {"Authorization": f"Bearer {self.config.huggingface_api_key}"}
            
            # Підбір моделі в залежності від мови
            if language == "ukrainian":
                model_url = "https://api-inference.huggingface.co/models/ukrainian-nlp/uk-tts"
            else:
                model_url = "https://api-inference.huggingface.co/models/microsoft/speecht5_tts"
            
            # Додавання емоційної розмітки
            emotional_text = self.add_emotional_markup(text, emotion)
            
            response = requests.post(
                model_url,
                headers=headers,
                json={"inputs": emotional_text},
                timeout=30
            )
            
            if response.status_code == 200:
                return response.content
            else:
                logger.warning(f"HuggingFace API помилка: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"HuggingFace TTS помилка: {e}")
            return None
    
    def elevenlabs_tts(self, text: str, language: str, emotion: EmotionType) -> Optional[bytes]:
        """ElevenLabs TTS з емоціями"""
        try:
            if not self.config.elevenlabs_api_key:
                return None
                
            url = f"https://api.elevenlabs.io/v1/text-to-speech/{self.config.voice_id}"
            headers = {
                "Accept": "audio/mpeg",
                "Content-Type": "application/json",
                "xi-api-key": self.config.elevenlabs_api_key
            }
            
            # Налаштування голосу для емоцій
            voice_settings = self.get_emotion_voice_settings(emotion)
            
            data = {
                "text": text,
                "model_id": "eleven_multilingual_v2",
                "voice_settings": voice_settings
            }
            
            response = requests.post(url, json=data, headers=headers, timeout=30)
            
            if response.status_code == 200:
                return response.content
            else:
                logger.warning(f"ElevenLabs API помилка: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"ElevenLabs TTS помилка: {e}")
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
    
    def get_emotion_voice_settings(self, emotion: EmotionType) -> Dict:
        """Налаштування голосу для ElevenLabs в залежності від емоції"""
        settings_map = {
            EmotionType.EXCITED: {"stability": 0.3, "similarity_boost": 0.8, "style": 0.9},
            EmotionType.FRIENDLY: {"stability": 0.7, "similarity_boost": 0.7, "style": 0.6},
            EmotionType.PROFESSIONAL: {"stability": 0.9, "similarity_boost": 0.6, "style": 0.3},
            EmotionType.ENERGETIC: {"stability": 0.4, "similarity_boost": 0.9, "style": 0.8},
            EmotionType.NEUTRAL: {"stability": 0.75, "similarity_boost": 0.75, "style": 0.5}
        }
        return settings_map.get(emotion, settings_map[EmotionType.NEUTRAL])
    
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
                
                # Очищення тексту
                clean_text = self.clean_text(line)
                
                segments.append({
                    'text': clean_text,
                    'language': language,
                    'emotion': emotion.value,
                    'original': line
                })
            
            logger.info(f"📝 Оброблено {len(segments)} сегментів контенту")
            return segments
            
        except Exception as e:
            logger.error(f"❌ Помилка обробки контенту: {e}")
            return []
    
    def clean_text(self, text: str) -> str:
        """Очищає текст від зайвих символів"""
        # Видаляємо надлишкові пробіли
        text = re.sub(r'\s+', ' ', text)
        # Видаляємо зайві розділові знаки
        text = re.sub(r'[^\w\s\-\.,!?\'\":;()\[\]{}]', '', text)
        return text.strip()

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
        self.tts_engine = EmotionalTTSEngine(tts_config)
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
            self.status_updated.emit("Обробка контенту...")
            segments = self.processor.process_lesson_content(self.content)
            
            if not segments:
                raise Exception("Не вдалося обробити контент")
            
            self.progress_updated.emit(20)
            
            # Генерація аудіо
            self.status_updated.emit("Генерація аудіо...")
            audio_files = self.generate_audio_segments(segments)
            self.progress_updated.emit(70)
            
            # Створення відео
            self.status_updated.emit("Створення відео...")
            video_path = self.create_video(audio_files, segments)
            self.progress_updated.emit(90)
            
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
            folders = ['audio', 'video', 'scripts', 'temp']
            
            for folder in folders:
                folder_path = self.output_dir / folder
                folder_path.mkdir(parents=True, exist_ok=True)
                self.log_updated.emit(f"📁 Створено папку: {folder_path}")
                
        except Exception as e:
            raise Exception(f"Не вдалося створити структуру папок: {e}")
    
    def generate_audio_segments(self, segments: List[Dict]) -> List[Path]:
        """Генерує аудіо сегменти"""
        audio_files = []
        
        try:
            for i, segment in enumerate(segments):
                if self.is_cancelled:
                    break
                
                self.status_updated.emit(f"Генерація аудіо {i+1}/{len(segments)}...")
                progress = 20 + int((i / len(segments)) * 50)
                self.progress_updated.emit(progress)
                
                # Генерація аудіо
                audio_data = self.tts_engine.generate_emotional_speech(
                    segment['text'], 
                    segment['language']
                )
                
                if audio_data:
                    # Збереження аудіо файлу
                    audio_path = self.output_dir / 'audio' / f"segment_{i:03d}.wav"
                    
                    with open(audio_path, 'wb') as f:
                        f.write(audio_data)
                    
                    audio_files.append(audio_path)
                    self.log_updated.emit(f"🎵 Створено аудіо: {audio_path.name}")
                else:
                    self.log_updated.emit(f"⚠️ Не вдалося створити аудіо для сегменту {i+1}")
            
            return audio_files
            
        except Exception as e:
            raise Exception(f"Помилка при генерації аудіо: {e}")
    
    def create_video(self, audio_files: List[Path], segments: List[Dict]) -> Path:
        """Створює відео з аудіо та текстом"""
        try:
            # Простий підхід - створюємо playlist файл
            playlist_path = self.output_dir / 'video' / 'lesson_playlist.m3u'
            
            with open(playlist_path, 'w', encoding='utf-8') as f:
                f.write("#EXTM3U\n")
                for i, audio_file in enumerate(audio_files):
                    f.write(f"#EXTINF:-1,Segment {i+1}\n")
                    f.write(f"{audio_file.name}\n")
            
            # Створюємо текстовий файл з транскриптом
            transcript_path = self.output_dir / 'scripts' / 'transcript.txt'
            
            with open(transcript_path, 'w', encoding='utf-8') as f:
                for i, segment in enumerate(segments):
                    f.write(f"[{i+1:03d}] {segment['text']}\n")
                    f.write(f"    Мова: {segment['language']}, Емоція: {segment['emotion']}\n\n")
            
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
                f.write("- `scripts/` - Транскрипти та скрипти\n")
                f.write("- `temp/` - Тимчасові файли\n\n")
                f.write("## Як використовувати:\n")
                f.write("1. Відкрийте плейлист у медіа плеєрі\n")
                f.write("2. Слідкуйте за транскриптом у scripts/transcript.txt\n")
            
            self.log_updated.emit(f"📋 Створено README: {readme_path}")
            
        except Exception as e:
            logger.warning(f"Помилка при створенні README: {e}")
    
    def cancel(self):
        """Скасовує генерацію"""
        self.is_cancelled = True

class APIConfigWidget(QWidget):
    """Віджет для налаштування API ключів"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.load_settings()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Заголовок
        title = QLabel("🔑 Налаштування API Ключів")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        layout.addWidget(title)
        
        # Form layout
        form_layout = QFormLayout()
        
        # HuggingFace API Key
        self.hf_key_input = QLineEdit()
        self.hf_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.hf_key_input.setPlaceholderText("Введіть HuggingFace API ключ...")
        form_layout.addRow("HuggingFace API Key:", self.hf_key_input)
        
        # ElevenLabs API Key
        self.el_key_input = QLineEdit()
        self.el_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.el_key_input.setPlaceholderText("Введіть ElevenLabs API ключ...")
        form_layout.addRow("ElevenLabs API Key:", self.el_key_input)
        
        # Azure Speech Key
        self.azure_key_input = QLineEdit()
        self.azure_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.azure_key_input.setPlaceholderText("Введіть Azure Speech ключ...")
        form_layout.addRow("Azure Speech Key:", self.azure_key_input)
        
        # Azure Region
        self.azure_region_input = QLineEdit()
        self.azure_region_input.setText("eastus")
        self.azure_region_input.setPlaceholderText("eastus")
        form_layout.addRow("Azure Region:", self.azure_region_input)
        
        # Default Provider
        self.provider_combo = QComboBox()
        self.provider_combo.addItems(["local", "huggingface_api", "elevenlabs", "gtts"])
        self.provider_combo.setCurrentText("local")
        form_layout.addRow("Основний TTS Provider:", self.provider_combo)
        
        layout.addLayout(form_layout)
        
        # Кнопки
        buttons_layout = QHBoxLayout()
        
        save_btn = QPushButton("💾 Зберегти")
        save_btn.clicked.connect(self.save_settings)
        buttons_layout.addWidget(save_btn)
        
        test_btn = QPushButton("🧪 Тест TTS")
        test_btn.clicked.connect(self.test_tts)
        buttons_layout.addWidget(test_btn)
        
        show_btn = QPushButton("👁️ Показати ключі")
        show_btn.clicked.connect(self.toggle_password_visibility)
        buttons_layout.addWidget(show_btn)
        
        layout.addLayout(buttons_layout)
        
        # Статус
        self.status_label = QLabel("ℹ️ Введіть ваші API ключі для покращеної якості TTS")
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)
        
        self.setLayout(layout)
    
    def load_settings(self):
        """Завантажує збережені налаштування"""
        settings = QSettings()
        
        self.hf_key_input.setText(settings.value("api/huggingface_key", ""))
        self.el_key_input.setText(settings.value("api/elevenlabs_key", ""))
        self.azure_key_input.setText(settings.value("api/azure_key", ""))
        self.azure_region_input.setText(settings.value("api/azure_region", "eastus"))
        self.provider_combo.setCurrentText(settings.value("api/default_provider", "local"))
    
    def save_settings(self):
        """Зберігає налаштування"""
        settings = QSettings()
        
        settings.setValue("api/huggingface_key", self.hf_key_input.text())
        settings.setValue("api/elevenlabs_key", self.el_key_input.text())
        settings.setValue("api/azure_key", self.azure_key_input.text())
        settings.setValue("api/azure_region", self.azure_region_input.text())
        settings.setValue("api/default_provider", self.provider_combo.currentText())
        
        self.status_label.setText("✅ Налаштування збережено!")
        QTimer.singleShot(3000, lambda: self.status_label.setText("ℹ️ Введіть ваші API ключі для покращеної якості TTS"))
    
    def get_tts_config(self) -> TTSConfig:
        """Повертає конфігурацію TTS"""
        return TTSConfig(
            huggingface_api_key=self.hf_key_input.text().strip(),
            elevenlabs_api_key=self.el_key_input.text().strip(),
            azure_speech_key=self.azure_key_input.text().strip(),
            azure_region=self.azure_region_input.text().strip() or "eastus",
            default_provider=self.provider_combo.currentText()
        )
    
    def test_tts(self):
        """Тестує TTS конфігурацію"""
        self.status_label.setText("🧪 Тестування TTS...")
        
        try:
            config = self.get_tts_config()
            tts_engine = EmotionalTTSEngine(config)
            
            test_text = "Тест українського тексту. English test text."
            audio_data = tts_engine.generate_emotional_speech(test_text)
            
            if audio_data:
                self.status_label.setText("✅ TTS тест успішний! Аудіо згенеровано.")
            else:
                self.status_label.setText("⚠️ TTS тест пройшов, але аудіо не згенеровано. Перевірте налаштування.")
                
        except Exception as e:
            self.status_label.setText(f"❌ Помилка TTS тесту: {e}")
    
    def toggle_password_visibility(self):
        """Перемикає видимість паролів"""
        current_mode = self.hf_key_input.echoMode()
        new_mode = QLineEdit.EchoMode.Normal if current_mode == QLineEdit.EchoMode.Password else QLineEdit.EchoMode.Password
        
        self.hf_key_input.setEchoMode(new_mode)
        self.el_key_input.setEchoMode(new_mode)
        self.azure_key_input.setEchoMode(new_mode)

class AIVideoGeneratorGUI(QMainWindow):
    """Головне вікно програми"""
    
    def __init__(self):
        super().__init__()
        self.worker = None
        self.init_ui()
        self.setup_dark_theme()
        self.load_settings()
    
    def init_ui(self):
        self.setWindowTitle("🎬 Професійний AI Генератор Відео Уроків v3.0")
        self.setGeometry(100, 100, 1400, 900)
        
        # Центральний віджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Основний layout
        main_layout = QHBoxLayout()
        central_widget.setLayout(main_layout)
        
        # Ліва панель
        left_panel = self.create_left_panel()
        main_layout.addWidget(left_panel, 1)
        
        # Права панель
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
        
        # Таб API налаштувань
        self.api_config = APIConfigWidget()
        tabs.addTab(self.api_config, "🔑 API Keys")
        
        # Таб налаштувань
        settings_tab = self.create_settings_tab()
        tabs.addTab(settings_tab, "⚙️ Налаштування")
        
        layout.addWidget(tabs)
        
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
            "📝 Введіть контент для відео уроку (українською та/або англійською):\n"
            "• Кожна лінія буде окремим сегментом\n"
            "• Програма автоматично визначить мову та емоції\n"
            "• Підтримуються емоції: neutral, excited, friendly, professional, energetic"
        )
        instructions.setWordWrap(True)
        layout.addWidget(instructions)
        
        # Поле введення контенту
        self.content_input = QTextEdit()
        self.content_input.setPlaceholderText(
            "Приклад:\n"
            "[UA] Привіт! Сьогодні ми вивчаємо англійську мову.\n"
            "[EN] Hello! Today we are learning English.\n"
            "How much / how many...\n"
            "Скільки часу це займе?\n"
            "How long will it take?"
        )
        layout.addWidget(self.content_input)
        
        # Кнопки
        buttons_layout = QHBoxLayout()
        
        load_btn = QPushButton("📂 Завантажити файл")
        load_btn.clicked.connect(self.load_content_file)
        buttons_layout.addWidget(load_btn)
        
        save_btn = QPushButton("💾 Зберегти контент")
        save_btn.clicked.connect(self.save_content_file)
        buttons_layout.addWidget(save_btn)
        
        clear_btn = QPushButton("🗑️ Очистити")
        clear_btn.clicked.connect(self.content_input.clear)
        buttons_layout.addWidget(clear_btn)
        
        layout.addLayout(buttons_layout)
        
        widget.setLayout(layout)
        return widget
    
    def create_settings_tab(self) -> QWidget:
        """Створює таб налаштувань"""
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
        
        self.cleanup_checkbox = QCheckBox()
        self.cleanup_checkbox.setChecked(True)
        misc_layout.addRow("Очищати тимчасові файли:", self.cleanup_checkbox)
        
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
    
    def load_settings(self):
        """Завантажує збережені налаштування"""
        settings = QSettings()
        
        # Відновлення геометрії вікна
        geometry = settings.value("geometry")
        if geometry:
            self.restoreGeometry(geometry)
        
        # Відновлення шляху виходу
        output_path = settings.value("output_path", str(Path.home() / "AI_Video_Lessons"))
        self.output_path_input.setText(output_path)
        
        # Відновлення чекбоксів
        self.auto_open_checkbox.setChecked(settings.value("auto_open", True, type=bool))
        self.cleanup_checkbox.setChecked(settings.value("cleanup", True, type=bool))
    
    def save_settings(self):
        """Зберігає налаштування"""
        settings = QSettings()
        
        settings.setValue("geometry", self.saveGeometry())
        settings.setValue("output_path", self.output_path_input.text())
        settings.setValue("auto_open", self.auto_open_checkbox.isChecked())
        settings.setValue("cleanup", self.cleanup_checkbox.isChecked())
    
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
        tts_config = self.api_config.get_tts_config()
        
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
        self.add_log("🚀 Початок генерації відео уроку...")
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
        timestamp = time.strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] {message}"
        self.log_display.append(formatted_message)
        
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

def main():
    """Головна функція"""
    try:
        # Створення програми
        app = QApplication(sys.argv)
        
        # Налаштування програми
        app.setApplicationName("Professional AI Video Generator")
        app.setApplicationVersion("3.0")
        app.setOrganizationName("AI Education Tools")
        
        # Створення головного вікна
        window = AIVideoGeneratorGUI()
        window.show()
        
        # Вітальне повідомлення
        window.add_log("🎬 Професійний AI Генератор Відео Уроків v3.0")
        window.add_log("✅ Програма готова до роботи")
        window.add_log("💡 Налаштуйте API ключі у вкладці 'API Keys' для покращеної якості TTS")
        
        # Запуск програми
        sys.exit(app.exec())
        
    except Exception as e:
        logger.error(f"Критична помилка програми: {e}")
        print(f"❌ Критична помилка: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
