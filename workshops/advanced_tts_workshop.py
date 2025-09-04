"""
🎤 ADVANCED TTS WORKSHOP - ВІДТОЧУВАННЯ ОЗВУЧКИ
==============================================

Спеціальна програма для налаштування та тестування TTS:
- Множинні API провайдери
- Детальні налаштування голосу
- Емоційна інтонація
- Миттєве тестування
- Порівняння якості
"""

import sys
import os
import json
import requests
import threading
import time
from pathlib import Path
import tempfile
import pygame
import io
import base64

# GUI Framework
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QTabWidget, QVBoxLayout, QHBoxLayout,
    QWidget, QPushButton, QLabel, QTextEdit, QProgressBar, QComboBox,
    QSlider, QLineEdit, QGroupBox, QCheckBox, QSpinBox, QFileDialog,
    QMessageBox, QFormLayout, QListWidget, QSplitter, QFrame
)
from PyQt6.QtCore import QThread, pyqtSignal, QTimer, Qt
from PyQt6.QtGui import QFont, QPixmap

# TTS Libraries
try:
    import pyttsx3
    pyttsx3_available = True
except ImportError:
    pyttsx3_available = False

try:
    from gtts import gTTS
    gtts_available = True
except ImportError:
    gtts_available = False

try:
    import librosa
    import soundfile as sf
    import numpy as np
    audio_processing_available = True
except ImportError:
    audio_processing_available = False

class AdvancedTTSEngine:
    """Розширений TTS двигун з множинними провайдерами"""
    
    def __init__(self):
        self.providers = {
            'pyttsx3': pyttsx3_available,
            'gtts': gtts_available,
            'huggingface': True,
            'elevenlabs': True,
            'openai': True
        }
        
        # Ініціалізація pygame для відтворення
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        
        # Налаштування голосів
        self.voice_settings = {
            'rate': 150,
            'volume': 0.9,
            'pitch': 0,
            'emotion': 'neutral',
            'language': 'uk',
            'gender': 'female'
        }
        
        # API ключі
        self.api_keys = {
            'huggingface': '',
            'elevenlabs': '',
            'openai': ''
        }
    
    def synthesize_pyttsx3(self, text):
        """Синтез через pyttsx3"""
        if not pyttsx3_available:
            return None, "pyttsx3 не доступний"
        
        try:
            engine = pyttsx3.init()
            
            # Налаштування голосу
            voices = engine.getProperty('voices')
            if voices:
                # Шукаємо українські або англійські голоси
                for voice in voices:
                    if 'uk' in voice.id.lower() or 'ukrainian' in voice.name.lower():
                        engine.setProperty('voice', voice.id)
                        break
                    elif self.voice_settings['gender'] == 'female' and 'female' in voice.name.lower():
                        engine.setProperty('voice', voice.id)
                        break
            
            engine.setProperty('rate', self.voice_settings['rate'])
            engine.setProperty('volume', self.voice_settings['volume'])
            
            # Збереження в тимчасовий файл
            temp_file = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
            engine.save_to_file(text, temp_file.name)
            engine.runAndWait()
            
            return temp_file.name, "Успішно згенеровано через pyttsx3"
            
        except Exception as e:
            return None, f"Помилка pyttsx3: {e}"
    
    def synthesize_gtts(self, text):
        """Синтез через Google TTS"""
        if not gtts_available:
            return None, "gTTS не доступний"
        
        try:
            # Визначення мови
            lang = 'uk' if self.voice_settings['language'] == 'uk' else 'en'
            
            # Створення TTS
            tts = gTTS(text=text, lang=lang, slow=False)
            
            # Збереження в тимчасовий файл
            temp_file = tempfile.NamedTemporaryFile(suffix='.mp3', delete=False)
            tts.save(temp_file.name)
            
            return temp_file.name, "Успішно згенеровано через Google TTS"
            
        except Exception as e:
            return None, f"Помилка gTTS: {e}"
    
    def synthesize_huggingface_api(self, text):
        """Синтез через HuggingFace API - ВИПРАВЛЕНА ВЕРСІЯ"""
        api_key = self.api_keys['huggingface'].strip()
        if not api_key:
            return None, "HuggingFace API ключ не налаштований"
        
        # Перевірка валідності ключа
        if not api_key.startswith('hf_') or len(api_key) < 20:
            return None, f"❌ Невалідний HuggingFace ключ. Має починатися з 'hf_' та містити >20 символів. Поточний: {api_key[:10]}..."
        
        try:
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "User-Agent": "TTS-Workshop/1.0"
            }
            
            print(f"🔑 Використовую ключ: {api_key[:10]}...{api_key[-5:]}")
            
            # РОБОЧІ моделі HuggingFace для TTS
            working_models = [
                "microsoft/speecht5_tts",
                "suno/bark-small", 
                "facebook/fastspeech2-en-ljspeech",
                "espnet/kan-bayashi_ljspeech_vits"
            ]
            
            # Очищення тексту від тегів [UA]/[EN]
            clean_text = text.replace('[UA]', '').replace('[EN]', '').strip()
            if len(clean_text) > 100:
                clean_text = clean_text[:100]  # Обмежуємо довжину
            
            print(f"📝 Обробляємо текст: '{clean_text[:50]}...'")
            
            for model in working_models:
                try:
                    url = f"https://api-inference.huggingface.co/models/{model}"
                    
                    # Спрощений запит для кращої сумісності
                    payload = {"inputs": clean_text}
                    
                    print(f"🔍 Тестуємо модель: {model}")
                    response = requests.post(url, headers=headers, json=payload, timeout=60)
                    
                    print(f"📊 Статус відповіді: {response.status_code}")
                    print(f"📋 Заголовки відповіді: {dict(response.headers)}")
                    
                    if response.status_code == 200:
                        # Перевіряємо тип контенту
                        content_type = response.headers.get('content-type', '')
                        content_length = len(response.content)
                        print(f"📋 Тип контенту: {content_type}, Розмір: {content_length} байт")
                        
                        if content_length > 1000:  # Аудіо файл має бути більшим
                            # Зберігаємо як WAV файл
                            temp_file = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
                            temp_file.write(response.content)
                            temp_file.close()
                            
                            print(f"✅ Успішно згенеровано через {model}, файл: {temp_file.name}")
                            return temp_file.name, f"✅ Успішно згенеровано через HuggingFace ({model})"
                        else:
                            error_text = response.text[:200] if response.text else "Пуста відповідь"
                            print(f"⚠️ Відповідь замала для аудіо: {error_text}")
                            
                    elif response.status_code == 503:
                        print(f"⏳ Модель {model} завантажується, чекаємо...")
                        time.sleep(10)  # Чекаємо завантаження моделі
                        continue
                    elif response.status_code == 429:
                        print(f"🚫 Досягнуто ліміт запитів для {model}")
                        time.sleep(5)
                        continue
                    elif response.status_code == 401:
                        return None, f"❌ Невалідний API ключ HuggingFace: {response.text}"
                    else:
                        error_text = response.text[:200] if response.text else "Невідома помилка"
                        print(f"❌ Помилка {response.status_code} для {model}: {error_text}")
                        
                except requests.exceptions.Timeout:
                    print(f"⏰ Таймаут для моделі {model}")
                    continue
                except Exception as model_error:
                    print(f"❌ Помилка моделі {model}: {model_error}")
                    continue
            
            return None, "❌ Всі HuggingFace моделі недоступні. Перевірте API ключ та спробуйте пізніше."
            
        except Exception as e:
            return None, f"❌ Критична помилка HuggingFace API: {e}"
    
    def try_inference_api_alternative(self, text, headers):
        """Альтернативний підхід через Inference API"""
        try:
            # Використовуємо найпростішу модель
            url = "https://api-inference.huggingface.co/models/espnet/kan-bayashi_ljspeech_vits"
            
            # Максимально простий запит
            response = requests.post(
                url, 
                headers=headers, 
                json={"inputs": text[:100]},  # Обмежуємо довжину тексту
                timeout=30
            )
            
            if response.status_code == 200 and len(response.content) > 100:
                temp_file = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
                temp_file.write(response.content)
                temp_file.close()
                return temp_file.name, "✅ Альтернативний метод HuggingFace успішний"
            
            # Останній шанс - використовуємо Bark через різні ендпойнти
            bark_models = [
                "suno/bark-small",
                "suno/bark"
            ]
            
            for bark_model in bark_models:
                try:
                    bark_url = f"https://api-inference.huggingface.co/models/{bark_model}"
                    bark_payload = {
                        "inputs": text[:50],  # Ще менше тексту для тесту
                        "options": {"wait_for_model": True}
                    }
                    
                    bark_response = requests.post(bark_url, headers=headers, json=bark_payload, timeout=45)
                    
                    if bark_response.status_code == 200 and len(bark_response.content) > 100:
                        temp_file = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
                        temp_file.write(bark_response.content)
                        temp_file.close()
                        return temp_file.name, f"✅ Bark модель {bark_model} працює!"
                        
                except:
                    continue
                    
            return None, "❌ Всі HuggingFace моделі недоступні або не відповідають"
            
        except Exception as e:
            return None, f"❌ Альтернативний метод не спрацював: {e}"
    
    def synthesize_elevenlabs_api(self, text):
        """Синтез через ElevenLabs API"""
        if not self.api_keys['elevenlabs']:
            return None, "ElevenLabs API ключ не налаштований"
        
        try:
            headers = {
                "Accept": "audio/mpeg",
                "Content-Type": "application/json",
                "xi-api-key": self.api_keys['elevenlabs']
            }
            
            # Вибір голосу залежно від налаштувань
            voice_id = "21m00Tcm4TlvDq8ikWAM"  # Rachel (female)
            if self.voice_settings['gender'] == 'male':
                voice_id = "29vD33N1CtxCmqQRPOHJ"  # Drew (male)
            
            url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
            
            data = {
                "text": text,
                "model_id": "eleven_multilingual_v2",
                "voice_settings": {
                    "stability": 0.5,
                    "similarity_boost": 0.75,
                    "style": 0.5,
                    "use_speaker_boost": True
                }
            }
            
            response = requests.post(url, json=data, headers=headers, timeout=30)
            
            if response.status_code == 200:
                temp_file = tempfile.NamedTemporaryFile(suffix='.mp3', delete=False)
                temp_file.write(response.content)
                temp_file.close()
                
                return temp_file.name, "Успішно згенеровано через ElevenLabs"
            else:
                return None, f"ElevenLabs помилка: {response.status_code}"
                
        except Exception as e:
            return None, f"Помилка ElevenLabs API: {e}"
    
    def synthesize_openai_api(self, text):
        """Синтез через OpenAI TTS API"""
        if not self.api_keys['openai']:
            return None, "OpenAI API ключ не налаштований"
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_keys['openai']}",
                "Content-Type": "application/json"
            }
            
            url = "https://api.openai.com/v1/audio/speech"
            
            # Вибір голосу
            voice = "nova" if self.voice_settings['gender'] == 'female' else "onyx"
            
            data = {
                "model": "tts-1-hd",
                "input": text,
                "voice": voice,
                "speed": self.voice_settings['rate'] / 150.0
            }
            
            response = requests.post(url, json=data, headers=headers, timeout=30)
            
            if response.status_code == 200:
                temp_file = tempfile.NamedTemporaryFile(suffix='.mp3', delete=False)
                temp_file.write(response.content)
                temp_file.close()
                
                return temp_file.name, "Успішно згенеровано через OpenAI"
            else:
                return None, f"OpenAI помилка: {response.status_code}"
                
        except Exception as e:
            return None, f"Помилка OpenAI API: {e}"
    
    def add_emotion_markup(self, text, emotion):
        """Додає емоційну розмітку до тексту"""
        emotion_markers = {
            'neutral': text,
            'excited': f"<speak><prosody rate='fast' pitch='+10%'>{text}</prosody></speak>",
            'calm': f"<speak><prosody rate='slow' pitch='-5%'>{text}</prosody></speak>",
            'happy': f"<speak><prosody rate='medium' pitch='+15%'>{text}</prosody></speak>",
            'serious': f"<speak><prosody rate='slow' pitch='-10%'>{text}</prosody></speak>"
        }
        
        return emotion_markers.get(emotion, text)
    
    def play_audio(self, file_path):
        """Відтворює аудіо файл"""
        try:
            pygame.mixer.music.load(file_path)
            pygame.mixer.music.play()
            return True, "Відтворення розпочато"
        except Exception as e:
            return False, f"Помилка відтворення: {e}"
    
    def stop_audio(self):
        """Зупиняє відтворення"""
        pygame.mixer.music.stop()

class TTSTestWorker(QThread):
    """Робочий потік для тестування TTS"""
    
    finished = pyqtSignal(str, str, str)  # provider, file_path, message
    error = pyqtSignal(str, str)  # provider, error_message
    
    def __init__(self, tts_engine, provider, text):
        super().__init__()
        self.tts_engine = tts_engine
        self.provider = provider
        self.text = text
    
    def run(self):
        """Запуск синтезу"""
        try:
            if self.provider == 'pyttsx3':
                file_path, message = self.tts_engine.synthesize_pyttsx3(self.text)
            elif self.provider == 'gtts':
                file_path, message = self.tts_engine.synthesize_gtts(self.text)
            elif self.provider == 'huggingface':
                file_path, message = self.tts_engine.synthesize_huggingface_api(self.text)
            elif self.provider == 'elevenlabs':
                file_path, message = self.tts_engine.synthesize_elevenlabs_api(self.text)
            elif self.provider == 'openai':
                file_path, message = self.tts_engine.synthesize_openai_api(self.text)
            else:
                self.error.emit(self.provider, "Невідомий провайдер")
                return
            
            if file_path:
                self.finished.emit(self.provider, file_path, message)
            else:
                self.error.emit(self.provider, message)
                
        except Exception as e:
            self.error.emit(self.provider, f"Помилка: {e}")

class AdvancedTTSWorkshop(QMainWindow):
    """Головне вікно TTS Workshop"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🎤 ADVANCED TTS WORKSHOP - ВІДТОЧУВАННЯ ОЗВУЧКИ")
        self.setGeometry(100, 100, 1200, 800)
        
        # Ініціалізація TTS
        self.tts_engine = AdvancedTTSEngine()
        self.current_audio_files = {}
        self.test_workers = {}
        
        # Створення інтерфейсу
        self.create_ui()
        
        # Завантаження налаштувань
        self.load_settings()
    
    def create_ui(self):
        """Створення інтерфейсу"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Головний макет
        main_layout = QHBoxLayout(central_widget)
        
        # Ліва панель - налаштування
        left_panel = self.create_settings_panel()
        main_layout.addWidget(left_panel, 1)
        
        # Права панель - тестування
        right_panel = self.create_testing_panel()
        main_layout.addWidget(right_panel, 2)
    
    def create_settings_panel(self):
        """Створення панелі налаштувань"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # Заголовок
        title = QLabel("⚙️ НАЛАШТУВАННЯ TTS")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #2E7D32; margin: 10px;")
        layout.addWidget(title)
        
        # API ключі
        api_group = QGroupBox("🔐 API КЛЮЧІ")
        api_layout = QFormLayout(api_group)
        
        self.hf_key_input = QLineEdit()
        self.hf_key_input.setPlaceholderText("Введіть HuggingFace API ключ...")
        self.hf_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        api_layout.addRow("HuggingFace:", self.hf_key_input)
        
        self.elevenlabs_key_input = QLineEdit()
        self.elevenlabs_key_input.setPlaceholderText("Введіть ElevenLabs API ключ...")
        self.elevenlabs_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        api_layout.addRow("ElevenLabs:", self.elevenlabs_key_input)
        
        self.openai_key_input = QLineEdit()
        self.openai_key_input.setPlaceholderText("Введіть OpenAI API ключ...")
        self.openai_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        api_layout.addRow("OpenAI:", self.openai_key_input)
        
        layout.addWidget(api_group)
        
        # Налаштування голосу
        voice_group = QGroupBox("🎵 НАЛАШТУВАННЯ ГОЛОСУ")
        voice_layout = QFormLayout(voice_group)
        
        self.language_combo = QComboBox()
        self.language_combo.addItems(["uk - Українська", "en - English"])
        voice_layout.addRow("Мова:", self.language_combo)
        
        self.gender_combo = QComboBox()
        self.gender_combo.addItems(["female - Жіночий", "male - Чоловічий"])
        voice_layout.addRow("Стать:", self.gender_combo)
        
        self.rate_slider = QSlider(Qt.Orientation.Horizontal)
        self.rate_slider.setRange(50, 300)
        self.rate_slider.setValue(150)
        self.rate_label = QLabel("150")
        rate_layout = QHBoxLayout()
        rate_layout.addWidget(self.rate_slider)
        rate_layout.addWidget(self.rate_label)
        voice_layout.addRow("Швидкість:", rate_layout)
        
        self.volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(90)
        self.volume_label = QLabel("90%")
        volume_layout = QHBoxLayout()
        volume_layout.addWidget(self.volume_slider)
        volume_layout.addWidget(self.volume_label)
        voice_layout.addRow("Гучність:", volume_layout)
        
        self.emotion_combo = QComboBox()
        self.emotion_combo.addItems([
            "neutral - Нейтральний",
            "excited - Збуджений", 
            "calm - Спокійний",
            "happy - Щасливий",
            "serious - Серйозний"
        ])
        voice_layout.addRow("Емоція:", self.emotion_combo)
        
        layout.addWidget(voice_group)
        
        # Кнопки управління
        buttons_layout = QVBoxLayout()
        
        # Кнопка перевірки API ключів
        test_keys_btn = QPushButton("🔍 ПЕРЕВІРИТИ API КЛЮЧІ")
        test_keys_btn.clicked.connect(self.test_api_keys)
        test_keys_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                font-weight: bold;
                padding: 8px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #F57C00;
            }
        """)
        buttons_layout.addWidget(test_keys_btn)
        
        save_settings_btn = QPushButton("💾 Зберегти налаштування")
        save_settings_btn.clicked.connect(self.save_settings)
        buttons_layout.addWidget(save_settings_btn)
        
        load_settings_btn = QPushButton("📂 Завантажити налаштування")
        load_settings_btn.clicked.connect(self.load_settings)
        buttons_layout.addWidget(load_settings_btn)
        
        layout.addLayout(buttons_layout)
        
        # Підключення сигналів
        self.rate_slider.valueChanged.connect(lambda v: self.rate_label.setText(str(v)))
        self.volume_slider.valueChanged.connect(lambda v: self.volume_label.setText(f"{v}%"))
        
        layout.addStretch()
        return panel
    
    def create_testing_panel(self):
        """Створення панелі тестування"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # Заголовок
        title = QLabel("🎤 ТЕСТУВАННЯ TTS")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #1976D2; margin: 10px;")
        layout.addWidget(title)
        
        # Текст для тестування
        text_group = QGroupBox("📝 ТЕКСТ ДЛЯ ОЗВУЧУВАННЯ")
        text_layout = QVBoxLayout(text_group)
        
        self.test_text = QTextEdit()
        self.test_text.setPlaceholderText("Введіть текст для тестування озвучки...\n\nПриклади:\n- [UA] Привіт! Сьогодні ми вивчаємо англійську.\n- [EN] Hello! Today we're learning English.\n- Змішаний текст з емоціями.")
        self.test_text.setMaximumHeight(150)
        text_layout.addWidget(self.test_text)
        
        # Швидкі тексти
        quick_texts_layout = QHBoxLayout()
        
        quick_uk_btn = QPushButton("🇺🇦 Український тест")
        quick_uk_btn.clicked.connect(lambda: self.test_text.setPlainText("[UA] Привіт! Сьогодні ми вивчаємо англійську мову. Це дуже захоплююче!"))
        quick_texts_layout.addWidget(quick_uk_btn)
        
        quick_en_btn = QPushButton("🇬🇧 English тест")
        quick_en_btn.clicked.connect(lambda: self.test_text.setPlainText("[EN] Hello! Today we're learning English. It's very exciting!"))
        quick_texts_layout.addWidget(quick_en_btn)
        
        quick_mixed_btn = QPushButton("🌍 Змішаний тест")
        quick_mixed_btn.clicked.connect(lambda: self.test_text.setPlainText("[UA] Привіт! [EN] Hello! [UA] Як справи? [EN] How are you?"))
        quick_texts_layout.addWidget(quick_mixed_btn)
        
        text_layout.addLayout(quick_texts_layout)
        layout.addWidget(text_group)
        
        # Провайдери TTS
        providers_group = QGroupBox("🔊 TTS ПРОВАЙДЕРИ")
        providers_layout = QVBoxLayout(providers_group)
        
        # Список провайдерів з кнопками
        self.provider_widgets = {}
        
        providers = [
            ('pyttsx3', '🔧 Local pyttsx3', 'Локальний синтез'),
            ('gtts', '🌐 Google TTS', 'Google Text-to-Speech'),
            ('huggingface', '🤗 HuggingFace', 'HuggingFace API'),
            ('elevenlabs', '🎭 ElevenLabs', 'ElevenLabs API'),
            ('openai', '🤖 OpenAI', 'OpenAI TTS API')
        ]
        
        for provider_id, name, description in providers:
            provider_frame = QFrame()
            provider_frame.setFrameStyle(QFrame.Shape.Box)
            provider_layout = QHBoxLayout(provider_frame)
            
            # Інформація про провайдер
            info_layout = QVBoxLayout()
            name_label = QLabel(name)
            name_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
            desc_label = QLabel(description)
            desc_label.setStyleSheet("color: #666; font-size: 9px;")
            info_layout.addWidget(name_label)
            info_layout.addWidget(desc_label)
            provider_layout.addLayout(info_layout)
            
            # Кнопки
            test_btn = QPushButton("🎤 Тест")
            test_btn.clicked.connect(lambda checked, p=provider_id: self.test_provider(p))
            provider_layout.addWidget(test_btn)
            
            play_btn = QPushButton("▶️ Грати")
            play_btn.clicked.connect(lambda checked, p=provider_id: self.play_provider_audio(p))
            play_btn.setEnabled(False)
            provider_layout.addWidget(play_btn)
            
            save_btn = QPushButton("💾 Зберегти")
            save_btn.clicked.connect(lambda checked, p=provider_id: self.save_provider_audio(p))
            save_btn.setEnabled(False)
            provider_layout.addWidget(save_btn)
            
            # Статус
            status_label = QLabel("Готовий")
            status_label.setStyleSheet("color: #666; font-size: 9px;")
            provider_layout.addWidget(status_label)
            
            self.provider_widgets[provider_id] = {
                'frame': provider_frame,
                'test_btn': test_btn,
                'play_btn': play_btn,
                'save_btn': save_btn,
                'status': status_label
            }
            
            providers_layout.addWidget(provider_frame)
        
        layout.addWidget(providers_group)
        
        # Глобальні кнопки
        global_buttons = QHBoxLayout()
        
        test_all_btn = QPushButton("🚀 ТЕСТУВАТИ ВСІ")
        test_all_btn.clicked.connect(self.test_all_providers)
        test_all_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF5722;
                color: white;
                font-weight: bold;
                padding: 10px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #E64A19;
            }
        """)
        global_buttons.addWidget(test_all_btn)
        
        stop_all_btn = QPushButton("⏹️ ЗУПИНИТИ ВСЕ")
        stop_all_btn.clicked.connect(self.stop_all_audio)
        global_buttons.addWidget(stop_all_btn)
        
        layout.addLayout(global_buttons)
        
        # Лог результатів
        log_group = QGroupBox("📋 РЕЗУЛЬТАТИ ТЕСТУВАННЯ")
        log_layout = QVBoxLayout(log_group)
        
        self.results_log = QTextEdit()
        self.results_log.setMaximumHeight(200)
        self.results_log.setReadOnly(True)
        log_layout.addWidget(self.results_log)
        
        clear_log_btn = QPushButton("🗑️ Очистити лог")
        clear_log_btn.clicked.connect(self.results_log.clear)
        log_layout.addWidget(clear_log_btn)
        
        layout.addWidget(log_group)
        
        return panel
    
    def update_tts_settings(self):
        """Оновлює налаштування TTS з очищенням ключів"""
        # API ключі з очищенням від зайвих символів
        self.tts_engine.api_keys['huggingface'] = self.hf_key_input.text().strip().replace('\n', '').replace('\r', '')
        self.tts_engine.api_keys['elevenlabs'] = self.elevenlabs_key_input.text().strip().replace('\n', '').replace('\r', '')
        self.tts_engine.api_keys['openai'] = self.openai_key_input.text().strip().replace('\n', '').replace('\r', '')
        
        # Логування для відладки
        hf_key = self.tts_engine.api_keys['huggingface']
        if hf_key:
            self.log_result(f"🔑 HuggingFace ключ: {hf_key[:10]}...{hf_key[-5:]} (довжина: {len(hf_key)})")
        
        # Налаштування голосу
        self.tts_engine.voice_settings['language'] = self.language_combo.currentText().split(' - ')[0]
        self.tts_engine.voice_settings['gender'] = self.gender_combo.currentText().split(' - ')[0]
        self.tts_engine.voice_settings['rate'] = self.rate_slider.value()
        self.tts_engine.voice_settings['volume'] = self.volume_slider.value() / 100.0
        self.tts_engine.voice_settings['emotion'] = self.emotion_combo.currentText().split(' - ')[0]
    
    def test_provider(self, provider_id):
        """Тестує конкретний провайдер"""
        text = self.test_text.toPlainText().strip()
        if not text:
            QMessageBox.warning(self, "Попередження", "Введіть текст для тестування!")
            return
        
        # Оновлення налаштувань
        self.update_tts_settings()
        
        # Оновлення статусу
        widgets = self.provider_widgets[provider_id]
        widgets['status'].setText("⏳ Генерування...")
        widgets['test_btn'].setEnabled(False)
        widgets['play_btn'].setEnabled(False)
        widgets['save_btn'].setEnabled(False)
        
        # Логування
        self.log_result(f"🎤 Початок тестування: {provider_id}")
        
        # Запуск робочого потоку
        worker = TTSTestWorker(self.tts_engine, provider_id, text)
        worker.finished.connect(self.on_test_finished)
        worker.error.connect(self.on_test_error)
        self.test_workers[provider_id] = worker
        worker.start()
    
    def test_all_providers(self):
        """Тестує всі доступні провайдери"""
        text = self.test_text.toPlainText().strip()
        if not text:
            QMessageBox.warning(self, "Попередження", "Введіть текст для тестування!")
            return
        
        self.log_result("🚀 ПОЧАТОК МАСОВОГО ТЕСТУВАННЯ ВСІХ ПРОВАЙДЕРІВ")
        
        for provider_id in self.provider_widgets.keys():
            self.test_provider(provider_id)
    
    def on_test_finished(self, provider_id, file_path, message):
        """Обробка завершення тестування"""
        widgets = self.provider_widgets[provider_id]
        widgets['status'].setText("✅ Готово")
        widgets['test_btn'].setEnabled(True)
        widgets['play_btn'].setEnabled(True)
        widgets['save_btn'].setEnabled(True)
        
        # Збереження файлу
        self.current_audio_files[provider_id] = file_path
        
        # Логування
        self.log_result(f"✅ {provider_id}: {message}")
        
        # Автоматичне відтворення для демонстрації
        self.play_provider_audio(provider_id)
    
    def on_test_error(self, provider_id, error_message):
        """Обробка помилки тестування"""
        widgets = self.provider_widgets[provider_id]
        widgets['status'].setText("❌ Помилка")
        widgets['test_btn'].setEnabled(True)
        
        # Логування
        self.log_result(f"❌ {provider_id}: {error_message}")
    
    def play_provider_audio(self, provider_id):
        """Відтворює аудіо від провайдера"""
        if provider_id not in self.current_audio_files:
            QMessageBox.warning(self, "Попередження", "Спочатку згенеруйте аудіо!")
            return
        
        file_path = self.current_audio_files[provider_id]
        success, message = self.tts_engine.play_audio(file_path)
        
        if success:
            self.log_result(f"▶️ Відтворення {provider_id}")
        else:
            self.log_result(f"❌ Помилка відтворення {provider_id}: {message}")
    
    def save_provider_audio(self, provider_id):
        """Зберігає аудіо від провайдера"""
        if provider_id not in self.current_audio_files:
            QMessageBox.warning(self, "Попередження", "Спочатку згенеруйте аудіо!")
            return
        
        file_path = self.current_audio_files[provider_id]
        save_path, _ = QFileDialog.getSaveFileName(
            self, f"Зберегти аудіо {provider_id}", 
            f"tts_{provider_id}_{int(time.time())}.wav",
            "Audio files (*.wav *.mp3);;All files (*.*)"
        )
        
        if save_path:
            try:
                import shutil
                shutil.copy2(file_path, save_path)
                self.log_result(f"💾 Збережено {provider_id}: {save_path}")
            except Exception as e:
                self.log_result(f"❌ Помилка збереження {provider_id}: {e}")
    
    def stop_all_audio(self):
        """Зупиняє всі аудіо"""
        self.tts_engine.stop_audio()
        self.log_result("⏹️ Зупинено всі аудіо")
    
    def test_api_keys(self):
        """Тестує всі API ключі"""
        self.log_result("🔍 ПЕРЕВІРКА API КЛЮЧІВ...")
        
        # HuggingFace
        hf_key = self.hf_key_input.text().strip()
        if hf_key:
            if hf_key.startswith('hf_') and len(hf_key) > 20:
                self.log_result(f"✅ HuggingFace ключ валідний: {hf_key[:10]}...{hf_key[-5:]}")
                # Тестовий запит
                try:
                    headers = {"Authorization": f"Bearer {hf_key}"}
                    response = requests.get("https://huggingface.co/api/whoami", headers=headers, timeout=10)
                    if response.status_code == 200:
                        user_info = response.json()
                        self.log_result(f"✅ HuggingFace автентифікація успішна: {user_info.get('name', 'Unknown')}")
                    else:
                        self.log_result(f"❌ HuggingFace автентифікація невдала: {response.status_code}")
                except Exception as e:
                    self.log_result(f"❌ Помилка перевірки HuggingFace: {e}")
            else:
                self.log_result("❌ HuggingFace ключ невалідний (має починатися з 'hf_' та містити >20 символів)")
        else:
            self.log_result("⚠️ HuggingFace ключ не введений")
        
        # ElevenLabs
        el_key = self.elevenlabs_key_input.text().strip()
        if el_key:
            if len(el_key) > 20:
                self.log_result(f"✅ ElevenLabs ключ валідний: {el_key[:10]}...{el_key[-5:]}")
                # Тестовий запит
                try:
                    headers = {"xi-api-key": el_key}
                    response = requests.get("https://api.elevenlabs.io/v1/user", headers=headers, timeout=10)
                    if response.status_code == 200:
                        user_info = response.json()
                        self.log_result(f"✅ ElevenLabs автентифікація успішна")
                    else:
                        self.log_result(f"❌ ElevenLabs автентифікація невдала: {response.status_code}")
                except Exception as e:
                    self.log_result(f"❌ Помилка перевірки ElevenLabs: {e}")
            else:
                self.log_result("❌ ElevenLabs ключ невалідний (занадто короткий)")
        else:
            self.log_result("⚠️ ElevenLabs ключ не введений")
        
        # OpenAI
        openai_key = self.openai_key_input.text().strip()
        if openai_key:
            if openai_key.startswith('sk-') and len(openai_key) > 40:
                self.log_result(f"✅ OpenAI ключ валідний: {openai_key[:10]}...{openai_key[-5:]}")
                # Тестовий запит
                try:
                    headers = {"Authorization": f"Bearer {openai_key}"}
                    response = requests.get("https://api.openai.com/v1/models", headers=headers, timeout=10)
                    if response.status_code == 200:
                        self.log_result("✅ OpenAI автентифікація успішна")
                    else:
                        self.log_result(f"❌ OpenAI автентифікація невдала: {response.status_code}")
                except Exception as e:
                    self.log_result(f"❌ Помилка перевірки OpenAI: {e}")
            else:
                self.log_result("❌ OpenAI ключ невалідний (має починатися з 'sk-' та містити >40 символів)")
        else:
            self.log_result("⚠️ OpenAI ключ не введений")
        
        self.log_result("🔍 Перевірка API ключів завершена")
    
    def log_result(self, message):
        """Додає запис до логу результатів з детальним логуванням"""
        timestamp = time.strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] {message}"
        self.results_log.append(formatted_message)
        
        # Також виводимо в консоль для відладки
        print(formatted_message)
    
    def save_settings(self):
        """Зберігає налаштування"""
        settings = {
            'api_keys': {
                'huggingface': self.hf_key_input.text(),
                'elevenlabs': self.elevenlabs_key_input.text(),
                'openai': self.openai_key_input.text()
            },
            'voice_settings': {
                'language': self.language_combo.currentIndex(),
                'gender': self.gender_combo.currentIndex(),
                'rate': self.rate_slider.value(),
                'volume': self.volume_slider.value(),
                'emotion': self.emotion_combo.currentIndex()
            }
        }
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Зберегти налаштування TTS", 
            f"tts_settings_{int(time.time())}.json",
            "JSON files (*.json);;All files (*.*)"
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(settings, f, indent=2, ensure_ascii=False)
                self.log_result(f"💾 Налаштування збережено: {file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Помилка", f"Не вдалося зберегти: {e}")
    
    def load_settings(self):
        """Завантажує налаштування"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Завантажити налаштування TTS", "",
            "JSON files (*.json);;All files (*.*)"
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
                
                # API ключі
                api_keys = settings.get('api_keys', {})
                self.hf_key_input.setText(api_keys.get('huggingface', ''))
                self.elevenlabs_key_input.setText(api_keys.get('elevenlabs', ''))
                self.openai_key_input.setText(api_keys.get('openai', ''))
                
                # Налаштування голосу
                voice_settings = settings.get('voice_settings', {})
                self.language_combo.setCurrentIndex(voice_settings.get('language', 0))
                self.gender_combo.setCurrentIndex(voice_settings.get('gender', 0))
                self.rate_slider.setValue(voice_settings.get('rate', 150))
                self.volume_slider.setValue(voice_settings.get('volume', 90))
                self.emotion_combo.setCurrentIndex(voice_settings.get('emotion', 0))
                
                self.log_result(f"📂 Налаштування завантажено: {file_path}")
                
            except Exception as e:
                QMessageBox.critical(self, "Помилка", f"Не вдалося завантажити: {e}")

def main():
    """Головна функція"""
    app = QApplication(sys.argv)
    
    # Налаштування програми
    app.setApplicationName("Advanced TTS Workshop")
    app.setApplicationVersion("1.0")
    
    # Створення вікна
    workshop = AdvancedTTSWorkshop()
    workshop.show()
    
    # Вітальне повідомлення
    workshop.log_result("🎤 ADVANCED TTS WORKSHOP - ВІДТОЧУВАННЯ ОЗВУЧКИ")
    workshop.log_result("✅ Програма готова до роботи")
    workshop.log_result("💡 Налаштуйте API ключі та протестуйте різні провайдери")
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
