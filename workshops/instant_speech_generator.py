#!/usr/bin/env python3
"""
Професійний AI Генератор з НЕГАЙНИМ ОЗВУЧУВАННЯМ - v4.0
"""

import sys
import os
import re
import time
import json
import requests
import tempfile
import threading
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
    QFormLayout, QGridLayout, QSlider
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

class InstantTTSEngine:
    """Швидкий TTS движок для негайного озвучування"""
    
    def __init__(self, config: TTSConfig = None):
        self.config = config or TTSConfig()
        self.language_detector = AdvancedLanguageDetector()
        self.temp_dir = Path(tempfile.gettempdir()) / "instant_tts"
        self.temp_dir.mkdir(exist_ok=True)
        self.current_audio_file = None
        logger.info("🎤 Ініціалізація InstantTTSEngine")
    
    def speak_now(self, text: str, callback=None) -> bool:
        """Негайно озвучує текст"""
        try:
            # Визначення мови та емоції
            language, emotion = self.language_detector.detect_language_and_emotion(text)
            
            logger.info(f"🎤 НЕГАЙНЕ ОЗВУЧУВАННЯ: '{text[:50]}...' (мова: {language}, емоція: {emotion.value})")
            
            # Спроба швидких TTS провайдерів
            success = False
            
            # 1. Локальний TTS (найшвидший)
            if pyttsx3:
                success = self._local_speak_now(text, language, emotion)
            
            # 2. gTTS як fallback
            if not success and gTTS:
                success = self._gtts_speak_now(text, language)
            
            if success:
                logger.info("✅ Озвучування завершено!")
                if callback:
                    callback(True, "Озвучування успішне!")
                return True
            else:
                logger.error("❌ Не вдалося озвучити текст")
                if callback:
                    callback(False, "Помилка озвучування")
                return False
                
        except Exception as e:
            error_msg = f"Помилка озвучування: {e}"
            logger.error(f"❌ {error_msg}")
            if callback:
                callback(False, error_msg)
            return False
    
    def _local_speak_now(self, text: str, language: str, emotion: EmotionType) -> bool:
        """Локальне озвучування через pyttsx3"""
        try:
            engine = pyttsx3.init()
            
            # Налаштування голосу
            voices = engine.getProperty('voices')
            if voices:
                for voice in voices:
                    if language == "ukrainian" and ("uk" in voice.id.lower() or "ukrainian" in voice.id.lower()):
                        engine.setProperty('voice', voice.id)
                        break
                    elif language == "english" and ("en" in voice.id.lower() or "english" in voice.id.lower()):
                        engine.setProperty('voice', voice.id)
                        break
            
            # Налаштування швидкості та тембру відповідно до емоції
            emotion_settings = self._get_emotion_settings(emotion)
            engine.setProperty('rate', emotion_settings['rate'])
            engine.setProperty('volume', emotion_settings['volume'])
            
            # Негайне озвучування
            engine.say(text)
            engine.runAndWait()
            
            return True
            
        except Exception as e:
            logger.warning(f"Локальний TTS помилка: {e}")
            return False
    
    def _gtts_speak_now(self, text: str, language: str) -> bool:
        """Озвучування через gTTS з відтворенням"""
        try:
            lang_code = "uk" if language == "ukrainian" else "en"
            
            # Створення аудіо файлу
            timestamp = int(time.time() * 1000000)
            audio_path = self.temp_dir / f"instant_{timestamp}.mp3"
            
            tts = gTTS(text=text, lang=lang_code, slow=False)
            tts.save(str(audio_path))
            
            # Відтворення через pygame
            if pygame and pygame.mixer:
                pygame.mixer.music.load(str(audio_path))
                pygame.mixer.music.play()
                
                # Очікування завершення відтворення
                while pygame.mixer.music.get_busy():
                    time.sleep(0.1)
                
                self.current_audio_file = audio_path
                return True
            
            return False
            
        except Exception as e:
            logger.warning(f"gTTS помилка: {e}")
            return False
    
    def _get_emotion_settings(self, emotion: EmotionType) -> Dict:
        """Налаштування для емоцій"""
        settings_map = {
            EmotionType.EXCITED: {"rate": 220, "volume": 0.9},
            EmotionType.FRIENDLY: {"rate": 180, "volume": 0.8},
            EmotionType.PROFESSIONAL: {"rate": 150, "volume": 0.7},
            EmotionType.ENERGETIC: {"rate": 250, "volume": 1.0},
            EmotionType.NEUTRAL: {"rate": 200, "volume": 0.8}
        }
        return settings_map.get(emotion, settings_map[EmotionType.NEUTRAL])
    
    def stop_playback(self):
        """Зупиняє відтворення"""
        try:
            if pygame and pygame.mixer:
                pygame.mixer.music.stop()
            logger.info("⏹️ Відтворення зупинено")
        except Exception as e:
            logger.warning(f"Помилка зупинки: {e}")
    
    def cleanup(self):
        """Очищає тимчасові файли"""
        try:
            if self.current_audio_file and self.current_audio_file.exists():
                self.current_audio_file.unlink()
            logger.info("🧹 Тимчасові файли очищено")
        except Exception as e:
            logger.warning(f"Помилка очищення: {e}")

class InstantSpeechWidget(QWidget):
    """Віджет для негайного озвучування"""
    
    def __init__(self):
        super().__init__()
        self.tts_engine = InstantTTSEngine()
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Заголовок
        title = QLabel("🎤 НЕГАЙНЕ ОЗВУЧУВАННЯ")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # Поле для тексту
        text_label = QLabel("📝 Текст для озвучування:")
        layout.addWidget(text_label)
        
        self.speech_input = QTextEdit()
        self.speech_input.setPlaceholderText(
            "Введіть текст для негайного озвучування...\n\n"
            "Приклади:\n"
            "• Привіт! Як справи?\n"
            "• Hello! How are you?\n"
            "• Це дуже важливе повідомлення!\n"
            "• This is a very important message!"
        )
        self.speech_input.setMaximumHeight(150)
        layout.addWidget(self.speech_input)
        
        # Кнопки управління
        buttons_layout = QHBoxLayout()
        
        self.speak_btn = QPushButton("🎤 ОЗВУЧИТИ ЗАРАЗ!")
        self.speak_btn.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        self.speak_btn.setStyleSheet("""
            QPushButton {
                background-color: #ff6b35;
                color: white;
                border: none;
                padding: 15px 25px;
                border-radius: 8px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #ff8c42;
            }
            QPushButton:pressed {
                background-color: #d44f2a;
            }
        """)
        self.speak_btn.clicked.connect(self.speak_now)
        buttons_layout.addWidget(self.speak_btn)
        
        self.stop_btn = QPushButton("⏹️ Стоп")
        self.stop_btn.clicked.connect(self.stop_speech)
        buttons_layout.addWidget(self.stop_btn)
        
        self.clear_btn = QPushButton("🗑️ Очистити")
        self.clear_btn.clicked.connect(self.speech_input.clear)
        buttons_layout.addWidget(self.clear_btn)
        
        layout.addLayout(buttons_layout)
        
        # Швидкі фрази
        quick_group = QGroupBox("⚡ Швидкі фрази")
        quick_layout = QGridLayout()
        
        quick_phrases = [
            ("🇺🇦 Привіт!", "Привіт! Як справи?"),
            ("🇬🇧 Hello!", "Hello! How are you?"),
            ("🇺🇦 Дякую", "Дякую за увагу!"),
            ("🇬🇧 Thank you", "Thank you for your attention!"),
            ("🇺🇦 Важливо!", "Це дуже важливо!"),
            ("🇬🇧 Important!", "This is very important!"),
        ]
        
        for i, (label, text) in enumerate(quick_phrases):
            btn = QPushButton(label)
            btn.clicked.connect(lambda checked, t=text: self.quick_speak(t))
            quick_layout.addWidget(btn, i // 3, i % 3)
        
        quick_group.setLayout(quick_layout)
        layout.addWidget(quick_group)
        
        # Статус
        self.status_label = QLabel("🎯 Готовий до озвучування")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)
        
        # Налаштування голосу
        voice_group = QGroupBox("🔧 Налаштування голосу")
        voice_layout = QFormLayout()
        
        # Швидкість
        self.speed_slider = QSlider(Qt.Orientation.Horizontal)
        self.speed_slider.setMinimum(50)
        self.speed_slider.setMaximum(300)
        self.speed_slider.setValue(200)
        self.speed_label = QLabel("200")
        speed_layout = QHBoxLayout()
        speed_layout.addWidget(self.speed_slider)
        speed_layout.addWidget(self.speed_label)
        self.speed_slider.valueChanged.connect(lambda v: self.speed_label.setText(str(v)))
        voice_layout.addRow("Швидкість:", speed_layout)
        
        # Гучність
        self.volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setMinimum(0)
        self.volume_slider.setMaximum(100)
        self.volume_slider.setValue(80)
        self.volume_label = QLabel("80%")
        volume_layout = QHBoxLayout()
        volume_layout.addWidget(self.volume_slider)
        volume_layout.addWidget(self.volume_label)
        self.volume_slider.valueChanged.connect(lambda v: self.volume_label.setText(f"{v}%"))
        voice_layout.addRow("Гучність:", volume_layout)
        
        voice_group.setLayout(voice_layout)
        layout.addWidget(voice_group)
        
        self.setLayout(layout)
    
    def speak_now(self):
        """Розпочинає озвучування"""
        text = self.speech_input.toPlainText().strip()
        if not text:
            self.status_label.setText("⚠️ Введіть текст для озвучування!")
            QTimer.singleShot(3000, lambda: self.status_label.setText("🎯 Готовий до озвучування"))
            return
        
        self.status_label.setText("🎤 Озвучування...")
        self.speak_btn.setEnabled(False)
        
        # Запуск в окремому потоці
        def speech_thread():
            success = self.tts_engine.speak_now(text, self.speech_callback)
        
        thread = threading.Thread(target=speech_thread)
        thread.daemon = True
        thread.start()
    
    def speech_callback(self, success: bool, message: str):
        """Callback після озвучування"""
        self.speak_btn.setEnabled(True)
        if success:
            self.status_label.setText("✅ Озвучування завершено!")
        else:
            self.status_label.setText(f"❌ {message}")
        
        QTimer.singleShot(3000, lambda: self.status_label.setText("🎯 Готовий до озвучування"))
    
    def quick_speak(self, text: str):
        """Швидке озвучування фрази"""
        self.speech_input.setPlainText(text)
        self.speak_now()
    
    def stop_speech(self):
        """Зупиняє озвучування"""
        self.tts_engine.stop_playback()
        self.status_label.setText("⏹️ Зупинено")
        self.speak_btn.setEnabled(True)
        QTimer.singleShot(2000, lambda: self.status_label.setText("🎯 Готовий до озвучування"))

class InstantSpeechGUI(QMainWindow):
    """Головне вікно програми з негайним озвучуванням"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.setup_dark_theme()
    
    def init_ui(self):
        self.setWindowTitle("🎤 НЕГАЙНЕ ОЗВУЧУВАННЯ - AI TTS v4.0")
        self.setGeometry(100, 100, 800, 700)
        
        # Центральний віджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout
        layout = QVBoxLayout()
        central_widget.setLayout(layout)
        
        # Заголовок програми
        main_title = QLabel("🎬 AI ГЕНЕРАТОР З НЕГАЙНИМ ОЗВУЧУВАННЯМ")
        main_title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        main_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_title.setStyleSheet("color: #ff6b35; margin: 10px;")
        layout.addWidget(main_title)
        
        # Табби
        tabs = QTabWidget()
        
        # Таб негайного озвучування
        instant_speech_tab = InstantSpeechWidget()
        tabs.addTab(instant_speech_tab, "🎤 ОЗВУЧИТИ ЗАРАЗ")
        
        # Таб контенту (для звичайної роботи)
        content_tab = self.create_content_tab()
        tabs.addTab(content_tab, "📄 Контент уроку")
        
        # Таб налаштувань
        settings_tab = self.create_settings_tab()
        tabs.addTab(settings_tab, "⚙️ Налаштування")
        
        layout.addWidget(tabs)
        
        # Статус бар
        self.status_bar = QLabel("🚀 Програма готова! Перейдіть на вкладку 'ОЗВУЧИТИ ЗАРАЗ' для негайного тестування!")
        self.status_bar.setStyleSheet("background-color: #2d2d2d; padding: 8px; border-radius: 4px;")
        layout.addWidget(self.status_bar)
    
    def create_content_tab(self) -> QWidget:
        """Створює таб для звичайного контенту"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Інструкції
        instructions = QLabel(
            "📝 Тут ви можете працювати з повним контентом уроку.\n"
            "Для швидкого тестування озвучування використовуйте вкладку '🎤 ОЗВУЧИТИ ЗАРАЗ'!"
        )
        instructions.setWordWrap(True)
        layout.addWidget(instructions)
        
        # Поле введення контенту
        self.content_input = QTextEdit()
        self.content_input.setPlaceholderText(
            "Введіть контент для повного уроку:\n\n"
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
        
        test_btn = QPushButton("🎤 Тест озвучування вибраного")
        test_btn.clicked.connect(self.test_selected_text)
        buttons_layout.addWidget(test_btn)
        
        layout.addLayout(buttons_layout)
        
        widget.setLayout(layout)
        return widget
    
    def create_settings_tab(self) -> QWidget:
        """Створює таб налаштувань"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Налаштування TTS
        tts_group = QGroupBox("🎤 Налаштування TTS")
        tts_layout = QFormLayout()
        
        # Вибір TTS провайдера
        self.tts_provider_combo = QComboBox()
        self.tts_provider_combo.addItems(["Локальний TTS (pyttsx3)", "Google TTS (gTTS)"])
        tts_layout.addRow("TTS Провайдер:", self.tts_provider_combo)
        
        # Автоочищення
        self.auto_cleanup_checkbox = QCheckBox()
        self.auto_cleanup_checkbox.setChecked(True)
        tts_layout.addRow("Автоочищення файлів:", self.auto_cleanup_checkbox)
        
        tts_group.setLayout(tts_layout)
        layout.addWidget(tts_group)
        
        # Інформація про систему
        info_group = QGroupBox("ℹ️ Інформація про систему")
        info_layout = QVBoxLayout()
        
        # Перевірка доступних TTS
        tts_status = []
        if pyttsx3:
            tts_status.append("✅ pyttsx3 (Локальний TTS)")
        else:
            tts_status.append("❌ pyttsx3 не знайдено")
        
        if gTTS and pygame:
            tts_status.append("✅ gTTS + pygame (Google TTS)")
        else:
            tts_status.append("❌ gTTS або pygame не знайдено")
        
        info_text = QLabel("\n".join(tts_status))
        info_layout.addWidget(info_text)
        
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)
        
        # Кнопки
        buttons_layout = QHBoxLayout()
        
        test_system_btn = QPushButton("🧪 Тест системи")
        test_system_btn.clicked.connect(self.test_system)
        buttons_layout.addWidget(test_system_btn)
        
        about_btn = QPushButton("ℹ️ Про програму")
        about_btn.clicked.connect(self.show_about)
        buttons_layout.addWidget(about_btn)
        
        layout.addLayout(buttons_layout)
        layout.addStretch()
        
        widget.setLayout(layout)
        return widget
    
    def setup_dark_theme(self):
        """Налаштовує темну тему"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1e1e1e;
                color: #ffffff;
            }
            QWidget {
                background-color: #1e1e1e;
                color: #ffffff;
            }
            QTextEdit, QLineEdit {
                background-color: #2d2d2d;
                border: 2px solid #404040;
                padding: 8px;
                border-radius: 6px;
                font-size: 11px;
            }
            QPushButton {
                background-color: #0d7377;
                border: none;
                padding: 10px 16px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 11px;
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
                border: 2px solid #404040;
                border-radius: 6px;
            }
            QTabBar::tab {
                background-color: #2d2d2d;
                padding: 12px 20px;
                margin-right: 2px;
                border-radius: 4px;
                font-weight: bold;
            }
            QTabBar::tab:selected {
                background-color: #0d7377;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #404040;
                border-radius: 6px;
                margin-top: 12px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 8px 0 8px;
            }
            QSlider::groove:horizontal {
                border: 1px solid #404040;
                height: 8px;
                background: #2d2d2d;
                border-radius: 4px;
            }
            QSlider::handle:horizontal {
                background: #0d7377;
                border: 1px solid #404040;
                width: 18px;
                border-radius: 9px;
            }
        """)
    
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
                self.status_bar.setText(f"📂 Завантажено: {file_path}")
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
                self.status_bar.setText(f"💾 Збережено: {file_path}")
            except Exception as e:
                QMessageBox.warning(self, "Помилка", f"Не вдалося зберегти файл: {e}")
    
    def test_selected_text(self):
        """Тестує озвучування вибраного тексту"""
        cursor = self.content_input.textCursor()
        selected_text = cursor.selectedText()
        
        if not selected_text:
            # Якщо нічого не вибрано, використовуємо перший рядок
            all_text = self.content_input.toPlainText()
            if all_text:
                selected_text = all_text.split('\n')[0]
        
        if selected_text:
            # Створюємо тимчасовий TTS engine
            tts = InstantTTSEngine()
            self.status_bar.setText("🎤 Тестування озвучування...")
            
            def test_thread():
                success = tts.speak_now(selected_text)
                if success:
                    self.status_bar.setText("✅ Тест озвучування завершено!")
                else:
                    self.status_bar.setText("❌ Помилка тестування озвучування")
            
            thread = threading.Thread(target=test_thread)
            thread.daemon = True
            thread.start()
        else:
            QMessageBox.warning(self, "Увага", "Виберіть текст для озвучування або введіть контент!")
    
    def test_system(self):
        """Тестує систему TTS"""
        test_text = "Тест системи озвучування. System test."
        tts = InstantTTSEngine()
        
        self.status_bar.setText("🧪 Тестування системи...")
        
        def system_test():
            success = tts.speak_now(test_text)
            if success:
                self.status_bar.setText("✅ Система працює коректно!")
            else:
                self.status_bar.setText("❌ Проблеми з системою TTS")
        
        thread = threading.Thread(target=system_test)
        thread.daemon = True
        thread.start()
    
    def show_about(self):
        """Показує інформацію про програму"""
        QMessageBox.about(
            self, "Про програму",
            "🎤 AI Генератор з Негайним Озвучуванням v4.0\n\n"
            "Функції:\n"
            "• Негайне озвучування тексту\n"
            "• Автоматичне визначення мови\n"
            "• Емоційний синтез мовлення\n"
            "• Підтримка українського та англійського\n"
            "• Швидкі фрази для тестування\n\n"
            "Розробник: AI Education Tools\n"
            "Версія: 4.0 (Негайне озвучування)"
        )

def main():
    """Головна функція"""
    try:
        # Створення програми
        app = QApplication(sys.argv)
        
        # Налаштування програми
        app.setApplicationName("AI Instant Speech Generator")
        app.setApplicationVersion("4.0")
        app.setOrganizationName("AI Education Tools")
        
        # Створення головного вікна
        window = InstantSpeechGUI()
        window.show()
        
        # Вітальне повідомлення
        logger.info("🎤 AI Генератор з Негайним Озвучуванням v4.0")
        logger.info("✅ Програма готова до роботи")
        logger.info("🎯 Використовуйте вкладку 'ОЗВУЧИТИ ЗАРАЗ' для негайного тестування!")
        
        # Запуск програми
        sys.exit(app.exec())
        
    except Exception as e:
        logger.error(f"Критична помилка програми: {e}")
        print(f"❌ Критична помилка: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
