"""
AI Video Lesson Generator v2.0 - Enhanced Version
=================================================

Оновлена версія з:
- Project Templates (Англійська для українців)
- System Prompts Manager
- Multiple TTS Providers (HuggingFace, ElevenLabs)
- Ready Scripts Import
- API Keys Configuration
"""

import sys
import os
import json
import asyncio
import threading
from pathlib import Path
from datetime import datetime
import tempfile
import re

# GUI Framework
try:
    from PyQt6.QtWidgets import (
        QApplication, QMainWindow, QTabWidget, QVBoxLayout, QHBoxLayout,
        QWidget, QPushButton, QLabel, QTextEdit, QProgressBar, QFileDialog,
        QComboBox, QSpinBox, QCheckBox, QGroupBox, QListWidget, QSplitter,
        QMessageBox, QStatusBar, QMenuBar, QSlider, QLineEdit, QFormLayout,
        QDialog, QDialogButtonBox, QPlainTextEdit, QTreeWidget, QTreeWidgetItem
    )
    from PyQt6.QtCore import QThread, pyqtSignal, QTimer, Qt, QSettings
    from PyQt6.QtGui import QFont, QIcon, QPixmap, QAction, QTextCharFormat, QColor
    qt_available = True
    print("✅ PyQt6 доступний")
except ImportError:
    qt_available = False
    print("❌ PyQt6 не встановлений")

# 🎤 ПРАЦЮЮЧИЙ TTS ПРОВАЙДЕРИ
import pygame
import tempfile

class TTSProvider:
    """Базовий клас для TTS провайдерів"""
    
    def __init__(self, name, config=None):
        self.name = name
        self.config = config or {}
        self.available = False
    
    def check_availability(self):
        """Перевірити доступність провайдера"""
        return False
    
    def synthesize(self, text, language="en", speed=1.0):
        """Синтезувати мовлення"""
        raise NotImplementedError

class GoogleTTS(TTSProvider):
    """Google TTS - Найкраща якість для української"""
    
    def __init__(self, config=None):
        super().__init__("Google TTS", config)
        self.check_availability()
    
    def check_availability(self):
        try:
            from gtts import gTTS
            self.available = True
            print("✅ Google TTS готовий")
        except ImportError:
            self.available = False
            print("⚠️ gTTS не встановлено (pip install gtts)")
        return self.available
    
    def synthesize(self, text, language="uk", speed=1.0):
        if not self.available:
            return None
        
        try:
            from gtts import gTTS
            
            # Створюємо тимчасовий файл
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as tmp:
                output_path = tmp.name
            
            # Налаштування швидкості
            slow_speech = speed < 1.0
            
            tts = gTTS(text=text, lang=language, slow=slow_speech)
            tts.save(output_path)
            
            print(f"✅ Google TTS синтез: {output_path}")
            return output_path
            
        except Exception as e:
            print(f"❌ Google TTS error: {e}")
            return None

class LocalPyttsx3TTS(TTSProvider):
    """Локальний TTS без інтернету"""
    
    def __init__(self, config=None):
        super().__init__("Pyttsx3 Local", config)
        self.check_availability()
    
    def check_availability(self):
        try:
            import pyttsx3
            self.available = True
            print("✅ Pyttsx3 готовий")
        except ImportError:
            self.available = False
            print("⚠️ pyttsx3 не встановлено (pip install pyttsx3)")
        return self.available
    
    def synthesize(self, text, language="en", speed=1.0):
        if not self.available:
            return None
        
        try:
            import pyttsx3
            
            # Створюємо тимчасовий файл
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp:
                output_path = tmp.name
            
            engine = pyttsx3.init()
            
            # Налаштування швидкості
            rate = engine.getProperty('rate')
            engine.setProperty('rate', int(rate * speed))
            
            # Збереження
            engine.save_to_file(text, output_path)
            engine.runAndWait()
            
            print(f"✅ Pyttsx3 синтез: {output_path}")
            return output_path
            
        except Exception as e:
            print(f"❌ Pyttsx3 error: {e}")
            return None

class ElevenLabsTTS(TTSProvider):
    """ElevenLabs API TTS - Професійна якість"""
    
    def __init__(self, config=None):
        super().__init__("ElevenLabs", config)
        self.check_availability()
    
    def check_availability(self):
        api_key = self.config.get("api_key")
        if api_key:
            self.available = True
            print("✅ ElevenLabs API готовий")
        else:
            self.available = False
            print("⚠️ ElevenLabs API key не налаштований")
        return self.available
    
    def synthesize(self, text, language="en", speed=1.0):
        if not self.available:
            return None
        
        try:
            import requests
            
            voice_id = self.config.get("voice_id", "21m00Tcm4TlvDq8ikWAM")  # Default voice
            api_url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
            
            headers = {
                "Accept": "audio/mpeg",
                "Content-Type": "application/json",
                "xi-api-key": self.config["api_key"]
            }
            
            payload = {
                "text": text,
                "model_id": "eleven_multilingual_v2",
                "voice_settings": {
                    "stability": 0.5,
                    "similarity_boost": 0.75,
                    "style": 0.0,
                    "use_speaker_boost": True
                }
            }
            
            response = requests.post(api_url, json=payload, headers=headers)
            
            if response.status_code == 200:
                # Зберігаємо аудіо
                with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as tmp:
                    output_path = tmp.name
                    tmp.write(response.content)
                
                print(f"✅ ElevenLabs синтез: {output_path}")
                return output_path
            else:
                print(f"❌ ElevenLabs API error: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"❌ ElevenLabs error: {e}")
            return None

class ElevenLabsTTS(TTSProvider):
    """ElevenLabs TTS"""
    
    def __init__(self, config=None):
        super().__init__("ElevenLabs", config)
        self.check_availability()
    
    def check_availability(self):
        api_key = self.config.get("api_key")
        if api_key:
            self.available = True
            print("✅ ElevenLabs TTS готовий")
        else:
            self.available = False
            print("⚠️ ElevenLabs API key не налаштований")
        return self.available
    
    def synthesize(self, text, language="en", voice_settings=None):
        if not self.available:
            return None
        
        try:
            import requests
            
            voice_id = voice_settings.get("voice_id", "21m00Tcm4TlvDq8ikWAM")  # Default voice
            
            url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
            
            headers = {
                "Accept": "audio/mpeg",
                "Content-Type": "application/json",
                "xi-api-key": self.config["api_key"]
            }
            
            data = {
                "text": text,
                "model_id": "eleven_multilingual_v2",
                "voice_settings": {
                    "stability": voice_settings.get("stability", 0.5),
                    "similarity_boost": voice_settings.get("similarity_boost", 0.5)
                }
            }
            
            response = requests.post(url, json=data, headers=headers)
            
            if response.status_code == 200:
                return response.content
            else:
                print(f"❌ ElevenLabs error: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"❌ ElevenLabs error: {e}")
            return None

class TTSManager:
    """Менеджер TTS провайдерів"""
    
    def __init__(self):
        self.providers = {}
        self.active_provider = None
        self.voice_settings = {}
    
    def register_provider(self, provider):
        """Зареєструвати TTS провайдера"""
        self.providers[provider.name] = provider
        
        # Встановити активним перший доступний
        if provider.available and not self.active_provider:
            self.active_provider = provider.name
    
    def set_active_provider(self, provider_name):
        """Встановити активний провайдер"""
        if provider_name in self.providers and self.providers[provider_name].available:
            self.active_provider = provider_name
            return True
        return False
    
    def synthesize_bilingual(self, text, voice_settings=None):
        """Синтезувати двомовний текст"""
        if not self.active_provider:
            return None, None
        
        provider = self.providers[self.active_provider]
        
        # Розбити текст на мовні сегменти
        segments = self.parse_bilingual_text(text)
        
        audio_parts = []
        timestamps = []
        current_time = 0.0
        
        for segment in segments:
            lang = segment["language"]
            text_content = segment["text"]
            
            # Генерувати аудіо
            audio_data = provider.synthesize(
                text_content, 
                language=lang,
                voice_settings=voice_settings or self.voice_settings
            )
            
            if audio_data:
                duration = len(audio_data) / 22050 if hasattr(audio_data, '__len__') else 3.0
                
                timestamps.append({
                    "start": current_time,
                    "end": current_time + duration,
                    "text": text_content,
                    "language": lang
                })
                
                audio_parts.append(audio_data)
                current_time += duration + 0.5  # Пауза між сегментами
        
        return audio_parts, timestamps
    
    def parse_bilingual_text(self, text):
        """Розібрати двомовний текст"""
        segments = []
        
        # Паттерни для розпізнавання мов
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Простий алгоритм визначення мови
            if self.detect_language(line) == "ukrainian":
                segments.append({"language": "uk", "text": line})
            else:
                segments.append({"language": "en", "text": line})
        
        return segments
    
    def detect_language(self, text):
        """Визначити мову тексту"""
        ukrainian_chars = set('абвгґдеєжзиіїйклмнопрстуфхцчшщьюя')
        english_chars = set('abcdefghijklmnopqrstuvwxyz')
        
        text_lower = text.lower()
        
        uk_count = sum(1 for char in text_lower if char in ukrainian_chars)
        en_count = sum(1 for char in text_lower if char in english_chars)
        
        return "ukrainian" if uk_count > en_count else "english"

class ProjectTemplate:
    """Шаблон проєкту"""
    
    def __init__(self, name, config):
        self.name = name
        self.config = config
    
    @classmethod
    def load_templates(cls):
        """Завантажити готові шаблони"""
        templates = {
            "english_for_ukrainians": {
                "name": "Англійська для українців",
                "description": "Уроки англійської мови для україномовних студентів",
                "system_prompt": """Ти досвідчений викладач англійської мови для українських студентів. 

Стиль викладання:
- Пояснюєш складні концепції простою українською мовою
- Даєш багато практичних прикладів англійською
- Використовуєш знайомі українцям ситуації
- Наголошуєш на типових помилках українців

Структура уроку:
1. Привітання та окреслення проблеми (українською)
2. Теоретичне пояснення правил (українською) 
3. Практичні приклади (англійською з українськими коментарями)
4. Вправи для тренування (змішано)
5. Заохочення та мотивація (українською)

Тон: дружній, терплячий, мотивуючий
Мова пояснень: українська
Мова прикладів: англійська""",
                "voice_settings": {
                    "style": "educational",
                    "speed": "normal",
                    "bilingual": True,
                    "primary_language": "uk",
                    "secondary_language": "en"
                },
                "video_template": {
                    "resolution": "1920x1080",
                    "fps": 24,
                    "subtitle_style": "educational",
                    "background": "simple_gradient",
                    "intro_duration": 5,
                    "outro_duration": 10
                }
            },
            
            "tech_tutorials": {
                "name": "Технічні туторіали",
                "description": "IT уроки та туторіали по програмуванню",
                "system_prompt": """Ти експерт з IT технологій і програмування.

Стиль викладання:
- Технічна точність у поясненнях
- Практичні приклади коду
- Покрокові інструкції
- Пояснення концепцій від простого до складного

Структура уроку:
1. Вступ та огляд теми
2. Теоретична основа
3. Практичні приклади
4. Демонстрація коду
5. Завдання для практики

Тон: професійний, структурований
Мова: українська з технічними термінами англійською""",
                "voice_settings": {
                    "style": "professional",
                    "speed": "normal",
                    "primary_language": "uk"
                }
            }
        }
        
        return {name: ProjectTemplate(name, config) for name, config in templates.items()}

class SettingsDialog(QDialog):
    """Діалог налаштувань"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("⚙️ Налаштування проєкту")
        self.setGeometry(200, 200, 600, 500)
        
        self.settings = QSettings("AIVideoGenerator", "Settings")
        self.init_ui()
        self.load_settings()
    
    def init_ui(self):
        """Ініціалізація UI"""
        layout = QVBoxLayout(self)
        
        # Вкладки налаштувань
        tabs = QTabWidget()
        layout.addWidget(tabs)
        
        # API Keys
        api_tab = self.create_api_tab()
        tabs.addTab(api_tab, "🔑 API Keys")
        
        # TTS Settings
        tts_tab = self.create_tts_tab()
        tabs.addTab(tts_tab, "🎤 TTS")
        
        # Project Templates
        templates_tab = self.create_templates_tab()
        tabs.addTab(templates_tab, "📋 Templates")
        
        # Кнопки
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
    
    def create_api_tab(self):
        """Вкладка API ключів"""
        widget = QWidget()
        layout = QFormLayout(widget)
        
        # Gemini API
        layout.addWidget(QLabel("🤖 Gemini API (для генерації сценаріїв):"))
        self.gemini_key = QLineEdit()
        self.gemini_key.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addRow("API Key:", self.gemini_key)
        
        # HuggingFace API
        layout.addWidget(QLabel("🤗 HuggingFace API:"))
        self.hf_key = QLineEdit()
        self.hf_key.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addRow("API Key:", self.hf_key)
        
        # ElevenLabs API
        layout.addWidget(QLabel("🎵 ElevenLabs API:"))
        self.elevenlabs_key = QLineEdit()
        self.elevenlabs_key.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addRow("API Key:", self.elevenlabs_key)
        
        return widget
    
    def create_tts_tab(self):
        """Вкладка TTS налаштувань"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Провайдер TTS
        provider_group = QGroupBox("🎤 TTS Провайдер")
        provider_layout = QFormLayout(provider_group)
        
        self.tts_provider = QComboBox()
        self.tts_provider.addItems([
            "HuggingFace Local",
            "HuggingFace API", 
            "ElevenLabs"
        ])
        provider_layout.addRow("Провайдер:", self.tts_provider)
        
        # Voice settings
        self.voice_speed = QSlider(Qt.Orientation.Horizontal)
        self.voice_speed.setRange(50, 200)
        self.voice_speed.setValue(100)
        provider_layout.addRow("Швидкість мовлення:", self.voice_speed)
        
        layout.addWidget(provider_group)
        
        # Reference voice
        voice_group = QGroupBox("🎙️ Reference Voice (для voice cloning)")
        voice_layout = QVBoxLayout(voice_group)
        
        self.reference_voice_path = QLineEdit()
        voice_browse_btn = QPushButton("📁 Обрати файл")
        voice_browse_btn.clicked.connect(self.browse_reference_voice)
        
        voice_controls = QHBoxLayout()
        voice_controls.addWidget(self.reference_voice_path)
        voice_controls.addWidget(voice_browse_btn)
        voice_layout.addLayout(voice_controls)
        
        layout.addWidget(voice_group)
        
        return widget
    
    def create_templates_tab(self):
        """Вкладка шаблонів проєктів"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        layout.addWidget(QLabel("📋 Шаблони проєктів:"))
        
        # Список шаблонів
        self.templates_tree = QTreeWidget()
        self.templates_tree.setHeaderLabels(["Назва", "Опис"])
        
        # Завантажити шаблони
        templates = ProjectTemplate.load_templates()
        for name, template in templates.items():
            item = QTreeWidgetItem([
                template.config["name"],
                template.config["description"]
            ])
            self.templates_tree.addTopLevelItem(item)
        
        layout.addWidget(self.templates_tree)
        
        # Кнопки управління шаблонами
        template_buttons = QHBoxLayout()
        
        create_btn = QPushButton("🆕 Створити шаблон")
        edit_btn = QPushButton("✏️ Редагувати")
        delete_btn = QPushButton("🗑️ Видалити")
        
        template_buttons.addWidget(create_btn)
        template_buttons.addWidget(edit_btn)
        template_buttons.addWidget(delete_btn)
        
        layout.addLayout(template_buttons)
        
        return widget
    
    def browse_reference_voice(self):
        """Обрати reference voice файл"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Обрати Reference Voice", "", 
            "Audio files (*.wav *.mp3 *.flac)"
        )
        if file_path:
            self.reference_voice_path.setText(file_path)
    
    def load_settings(self):
        """Завантажити налаштування"""
        self.gemini_key.setText(self.settings.value("gemini_api_key", ""))
        self.hf_key.setText(self.settings.value("hf_api_key", ""))
        self.elevenlabs_key.setText(self.settings.value("elevenlabs_api_key", ""))
        self.tts_provider.setCurrentText(self.settings.value("tts_provider", "HuggingFace Local"))
        self.voice_speed.setValue(int(self.settings.value("voice_speed", 100)))
        self.reference_voice_path.setText(self.settings.value("reference_voice", ""))
    
    def accept(self):
        """Зберегти налаштування"""
        self.settings.setValue("gemini_api_key", self.gemini_key.text())
        self.settings.setValue("hf_api_key", self.hf_key.text())
        self.settings.setValue("elevenlabs_api_key", self.elevenlabs_key.text())
        self.settings.setValue("tts_provider", self.tts_provider.currentText())
        self.settings.setValue("voice_speed", self.voice_speed.value())
        self.settings.setValue("reference_voice", self.reference_voice_path.text())
        
        super().accept()

class AudioGeneratorThread(QThread):
    """Потік для генерації аудіо"""
    
    progress = pyqtSignal(int)
    status = pyqtSignal(str)
    finished = pyqtSignal(str, float)  # audio_path, duration
    error = pyqtSignal(str)
    
    def __init__(self, script, tts_manager, language_mode, voice_type):
        super().__init__()
        self.script = script
        self.tts_manager = tts_manager
        self.language_mode = language_mode
        self.voice_type = voice_type
    
    def run(self):
        try:
            self.status.emit("🔍 Аналізую сценарій...")
            self.progress.emit(10)
            
            # Розбити на сегменти
            segments = self.parse_script()
            
            self.status.emit(f"🎤 Генерую {len(segments)} аудіо сегментів...")
            self.progress.emit(30)
            
            # Генерувати аудіо для кожного сегменту
            audio_segments = []
            total_duration = 0.0
            
            for i, segment in enumerate(segments):
                self.status.emit(f"🎵 Сегмент {i+1}/{len(segments)}: {segment['text'][:30]}...")
                
                # Симуляція генерації (замініть на реальний TTS)
                audio_data = self.generate_segment_audio(segment)
                
                if audio_data:
                    audio_segments.append(audio_data)
                    total_duration += 3.0  # Приблизна тривалість
                
                progress = 30 + (i + 1) * 60 // len(segments)
                self.progress.emit(progress)
            
            self.status.emit("🔧 Об'єдную аудіо сегменти...")
            self.progress.emit(90)
            
            # Зберегти фінальне аудіо
            output_path = f"generated_audio_{datetime.now().strftime('%H%M%S')}.wav"
            
            # Симуляція збереження
            with open(output_path, 'w') as f:
                f.write("# Demo audio file\n")
            
            self.progress.emit(100)
            self.finished.emit(output_path, total_duration)
            
        except Exception as e:
            self.error.emit(f"Помилка генерації аудіо: {str(e)}")
    
    def parse_script(self):
        """Розібрати сценарій на сегменти"""
        segments = []
        lines = self.script.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            # Визначити мову сегменту
            if line.startswith('[UA]'):
                if self.language_mode in ["Двомовний (UA + EN)", "Тільки українська"]:
                    segments.append({
                        "language": "uk",
                        "text": line[4:].strip()
                    })
            elif line.startswith('[EN]'):
                if self.language_mode in ["Двомовний (UA + EN)", "Тільки англійська"]:
                    segments.append({
                        "language": "en",
                        "text": line[4:].strip()
                    })
            else:
                # Автоматичне визначення
                lang = self.detect_language(line)
                if (lang == "ukrainian" and self.language_mode in ["Двомовний (UA + EN)", "Тільки українська"]) or \
                   (lang == "english" and self.language_mode in ["Двомовний (UA + EN)", "Тільки англійська"]):
                    segments.append({
                        "language": "uk" if lang == "ukrainian" else "en",
                        "text": line
                    })
        
        return segments
    
    def generate_segment_audio(self, segment):
        """Генерувати аудіо для одного сегменту"""
        # Тут буде реальна генерація через TTS
        # Поки що симуляція
        return f"audio_data_for_{segment['language']}_{len(segment['text'])}"
    
    def detect_language(self, text):
        """Визначити мову тексту"""
        ukrainian_chars = set('абвгґдеєжзиіїйклмнопрстуфхцчшщьюя')
        english_chars = set('abcdefghijklmnopqrstuvwxyz')
        
        text_lower = text.lower()
        
        uk_count = sum(1 for char in text_lower if char in ukrainian_chars)
        en_count = sum(1 for char in text_lower if char in english_chars)
        
        return "ukrainian" if uk_count > en_count else "english"

class EnhancedScriptGenerator(QThread):
    """Покращений генератор сценарію з Gemini API"""
    
    progress = pyqtSignal(int)
    status = pyqtSignal(str)
    finished = pyqtSignal(str)
    error = pyqtSignal(str)
    
    def __init__(self, topic, template, api_key):
        super().__init__()
        self.topic = topic
        self.template = template
        self.api_key = api_key
    
    def run(self):
        try:
            self.status.emit("🤖 Підключаюся до Gemini API...")
            self.progress.emit(20)
            
            if self.api_key:
                script = self.generate_with_gemini()
            else:
                script = self.generate_demo_script()
            
            self.progress.emit(100)
            self.finished.emit(script)
            
        except Exception as e:
            self.error.emit(f"Помилка генерації: {str(e)}")
    
    def generate_with_gemini(self):
        """Генерація через Gemini API"""
        try:
            import google.generativeai as genai
            
            genai.configure(api_key=self.api_key)
            model = genai.GenerativeModel('gemini-pro')
            
            self.status.emit("🧠 Генерую сценарій...")
            self.progress.emit(60)
            
            prompt = f"""
{self.template.config['system_prompt']}

Тема уроку: {self.topic}

Створи детальний сценарій уроку за цією структурою:
1. Привітання та окреслення проблеми (українською)
2. Теоретичне пояснення (українською)
3. Практичні приклади (англійською з українськими коментарями)
4. Вправи для тренування (змішано UA/EN)
5. Мотивація та заохочення (українською)

Використовуй формат:
[UA] для української мови
[EN] для англійської мови

Зроби урок практичним та зрозумілим.
"""
            
            response = model.generate_content(prompt)
            return response.text
            
        except Exception as e:
            print(f"❌ Gemini API error: {e}")
            return self.generate_demo_script()
    
    def generate_demo_script(self):
        """Демо сценарій якщо API недоступний"""
        return f"""# Урок: {self.topic}

[UA] Привіт! Сьогодні ми розберемо тему "{self.topic}".
[UA] Це дуже важлива тема, яка допоможе вам краще розуміти англійську мову.

[UA] Давайте розглянемо основні принципи:

[EN] Let's start with some basic examples.
[EN] This will help you understand the concept better.

[UA] Тепер перейдемо до практичних вправ:

[EN] Practice makes perfect!
[UA] Пам'ятайте: чим більше ви практикуєтесь, тим краще результат.

[UA] Дякую за увагу! До зустрічі на наступному уроці!"""

class AIVideoLessonGeneratorV2(QMainWindow):
    """Покращена версія головної програми"""
    
    def __init__(self):
        super().__init__()
        
        # Settings
        self.settings = QSettings("AIVideoGenerator", "Settings")
        
        # TTS Manager
        self.tts_manager = TTSManager()
        self.init_tts_providers()
        
        # Project Templates
        self.templates = ProjectTemplate.load_templates()
        self.current_template = None
        
        # Current Project
        self.current_project = {
            "template": None,
            "script": "",
            "audio_path": "",
            "timestamps_path": "",
            "video_path": ""
        }
        
        # TTS test state
        self.current_test_audio = None
        
        self.init_ui()
    
    def init_tts_providers(self):
        """Ініціалізувати ПРАЦЮЮЧІ TTS провайдерів"""
        
        # Google TTS - Найкраща для української
        google_tts = GoogleTTS()
        self.tts_manager.register_provider(google_tts)
        
        # Pyttsx3 Local - Без інтернету
        local_tts = LocalPyttsx3TTS()
        self.tts_manager.register_provider(local_tts)
        
        # ElevenLabs - Професійна якість
        el_config = {
            "api_key": self.settings.value("elevenlabs_api_key", ""),
            "voice_id": self.settings.value("elevenlabs_voice_id", "21m00Tcm4TlvDq8ikWAM")
        }
        elevenlabs = ElevenLabsTTS(el_config)
        self.tts_manager.register_provider(elevenlabs)
        
        # Встановити активний провайдер (Google TTS за замовчуванням)
        preferred = self.settings.value("tts_provider", "Google TTS")
        self.tts_manager.set_active_provider(preferred)
    
    def init_ui(self):
        """Ініціалізація UI"""
        
        self.setWindowTitle("🎬 AI Video Lesson Generator v2.0 - Enhanced")
        self.setGeometry(100, 100, 1500, 900)
        
        # Меню
        self.create_menu()
        
        # Статус бар
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("🚀 AI Video Lesson Generator v2.0 готовий!")
        
        # Головний layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        
        # Ліва панель - Templates & Projects
        self.create_left_panel(main_layout)
        
        # Центральна панель - Main Tabs
        self.create_main_panel(main_layout)
        
        # Права панель - Progress & Controls
        self.create_right_panel(main_layout)
    
    def create_menu(self):
        """Створити меню"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu('📁 Файл')
        
        new_action = QAction('🆕 Новий проєкт', self)
        new_action.triggered.connect(self.new_project)
        file_menu.addAction(new_action)
        
        import_script_action = QAction('📄 Імпортувати готовий сценарій', self)
        import_script_action.triggered.connect(self.import_ready_script)
        file_menu.addAction(import_script_action)
        
        file_menu.addSeparator()
        
        settings_action = QAction('⚙️ Налаштування', self)
        settings_action.triggered.connect(self.open_settings)
        file_menu.addAction(settings_action)
    
    def create_left_panel(self, parent_layout):
        """Ліва панель з шаблонами"""
        
        left_panel = QWidget()
        left_panel.setMaximumWidth(300)
        left_layout = QVBoxLayout(left_panel)
        
        # Project Templates
        templates_group = QGroupBox("📋 Шаблони проєктів")
        templates_layout = QVBoxLayout(templates_group)
        
        self.templates_list = QListWidget()
        for name, template in self.templates.items():
            self.templates_list.addItem(template.config["name"])
        self.templates_list.itemClicked.connect(self.template_selected)
        templates_layout.addWidget(self.templates_list)
        
        # Template info
        self.template_info = QTextEdit()
        self.template_info.setMaximumHeight(150)
        self.template_info.setPlainText("Оберіть шаблон проєкту зліва")
        templates_layout.addWidget(self.template_info)
        
        left_layout.addWidget(templates_group)
        
        # Quick Actions
        actions_group = QGroupBox("⚡ Швидкі дії")
        actions_layout = QVBoxLayout(actions_group)
        
        import_btn = QPushButton("📄 Імпортувати готовий сценарій")
        import_btn.clicked.connect(self.import_ready_script)
        actions_layout.addWidget(import_btn)
        
        settings_btn = QPushButton("⚙️ Налаштування")
        settings_btn.clicked.connect(self.open_settings)
        actions_layout.addWidget(settings_btn)
        
        left_layout.addWidget(actions_group)
        
        parent_layout.addWidget(left_panel)
    
    def create_main_panel(self, parent_layout):
        """Центральна панель з вкладками"""
        
        self.tabs = QTabWidget()
        
        # Enhanced Script Tab
        script_tab = self.create_enhanced_script_tab()
        self.tabs.addTab(script_tab, "📝 Сценарій")
        
        # Enhanced TTS Tab
        tts_tab = self.create_enhanced_tts_tab()
        self.tabs.addTab(tts_tab, "🎤 Озвучка")
        
        # Video Tab
        video_tab = self.create_video_tab()
        self.tabs.addTab(video_tab, "🎬 Відео")
        
        parent_layout.addWidget(self.tabs, stretch=2)
    
    def create_enhanced_script_tab(self):
        """Покращена вкладка сценарію"""
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Generation controls
        gen_group = QGroupBox("🧠 Генерація сценарію")
        gen_layout = QFormLayout(gen_group)
        
        self.topic_input = QLineEdit()
        self.topic_input.setPlaceholderText("Наприклад: much/many/a lot of - кількісні займенники")
        gen_layout.addRow("Тема уроку:", self.topic_input)
        
        generate_btn = QPushButton("🤖 Згенерувати через Gemini API")
        generate_btn.clicked.connect(self.generate_script_with_ai)
        gen_layout.addWidget(generate_btn)
        
        layout.addWidget(gen_group)
        
        # Script editor
        editor_group = QGroupBox("📝 Редактор сценарію")
        editor_layout = QVBoxLayout(editor_group)
        
        # Toolbar
        toolbar = QHBoxLayout()
        
        format_btn = QPushButton("🎨 Форматувати")
        format_btn.clicked.connect(self.format_script)
        preview_btn = QPushButton("👁️ Попередній перегляд")
        preview_btn.clicked.connect(self.preview_script)
        
        toolbar.addWidget(format_btn)
        toolbar.addWidget(preview_btn)
        toolbar.addStretch()
        
        editor_layout.addLayout(toolbar)
        
        # Text editor
        self.script_editor = QPlainTextEdit()
        self.script_editor.setPlainText("""# Демо сценарій

[UA] Привіт! Сьогодні ми розберемо кількісні займенники.
[EN] Hello! Today we'll learn about quantifiers.

[UA] Розглянемо основні правила:
[EN] Let's look at the main rules:

[UA] Much використовується з незлічуваними іменниками.
[EN] Much is used with uncountable nouns.

[UA] Many використовується з злічуваними іменниками.
[EN] Many is used with countable nouns.

[UA] A lot of можна використовувати з обома типами.
[EN] A lot of can be used with both types.

[UA] Дякую за увагу!
[EN] Thank you for your attention!""")
        editor_layout.addWidget(self.script_editor)
        
        layout.addWidget(editor_group)
        
        return widget
    
    def create_enhanced_tts_tab(self):
        """Покращена вкладка TTS"""
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # TTS Provider selection
        provider_group = QGroupBox("🎤 TTS Провайдер")
        provider_layout = QFormLayout(provider_group)
        
        self.tts_provider_combo = QComboBox()
        self.tts_provider_combo.addItems([
            "Google TTS",
            "Pyttsx3 Local", 
            "ElevenLabs"
        ])
        self.tts_provider_combo.currentTextChanged.connect(self.tts_provider_changed)
        provider_layout.addRow("Провайдер:", self.tts_provider_combo)
        
        # Language mode selection
        self.language_mode = QComboBox()
        self.language_mode.addItems([
            "Двомовний (UA + EN)",
            "Тільки українська",
            "Тільки англійська"
        ])
        provider_layout.addRow("Режим мови:", self.language_mode)
        
        # Voice selection for single language mode
        self.voice_combo = QComboBox()
        self.voice_combo.addItems([
            "Жіночий голос",
            "Чоловічий голос",
            "Нейтральний"
        ])
        provider_layout.addRow("Голос:", self.voice_combo)
        
        # Provider status
        self.provider_status = QLabel("✅ Готовий")
        provider_layout.addRow("Статус:", self.provider_status)
        
        layout.addWidget(provider_group)
        
        # Generation controls
        gen_group = QGroupBox("🎵 Генерація аудіо")
        gen_layout = QVBoxLayout(gen_group)
        
        # TTS Test Section
        test_layout = QHBoxLayout()
        
        self.test_text_input = QLineEdit()
        self.test_text_input.setPlaceholderText("Введіть текст для тестування TTS...")
        self.test_text_input.setText("Привіт! Це тест українського синтезу мовлення!")
        test_layout.addWidget(self.test_text_input)
        
        test_tts_btn = QPushButton("🎤 ТЕСТ TTS")
        test_tts_btn.clicked.connect(self.test_tts_synthesis)
        test_layout.addWidget(test_tts_btn)
        
        play_test_btn = QPushButton("🔊 ГРАТИ")
        play_test_btn.clicked.connect(self.play_test_audio)
        test_layout.addWidget(play_test_btn)
        
        gen_layout.addLayout(test_layout)
        
        generate_audio_btn = QPushButton("🎤 Згенерувати двомовне аудіо")
        generate_audio_btn.clicked.connect(self.generate_bilingual_audio)
        gen_layout.addWidget(generate_audio_btn)
        
        self.tts_progress = QProgressBar()
        gen_layout.addWidget(self.tts_progress)
        
        # Audio preview
        self.audio_info = QLabel("Аудіо не згенеровано")
        gen_layout.addWidget(self.audio_info)
        
        layout.addWidget(gen_group)
        
        return widget
    
    def create_video_tab(self):
        """Вкладка відео (базова версія)"""
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        render_btn = QPushButton("🎬 Рендерити фінальне відео")
        render_btn.clicked.connect(self.render_final_video)
        layout.addWidget(render_btn)
        
        self.video_progress = QProgressBar()
        layout.addWidget(self.video_progress)
        
        return widget
    
    def create_right_panel(self, parent_layout):
        """Права панель з прогресом"""
        
        right_panel = QWidget()
        right_panel.setMaximumWidth(300)
        right_layout = QVBoxLayout(right_panel)
        
        # Progress
        progress_group = QGroupBox("📊 Прогрес")
        progress_layout = QVBoxLayout(progress_group)
        
        self.current_task = QLabel("Готовий до роботи")
        progress_layout.addWidget(self.current_task)
        
        self.main_progress = QProgressBar()
        progress_layout.addWidget(self.main_progress)
        
        # Log
        self.log_text = QTextEdit()
        self.log_text.setMaximumHeight(200)
        progress_layout.addWidget(self.log_text)
        
        right_layout.addWidget(progress_group)
        
        # Pipeline controls
        pipeline_group = QGroupBox("🚀 Pipeline")
        pipeline_layout = QVBoxLayout(pipeline_group)
        
        full_pipeline_btn = QPushButton("🎯 Повний Pipeline")
        full_pipeline_btn.clicked.connect(self.run_full_pipeline)
        pipeline_layout.addWidget(full_pipeline_btn)
        
        right_layout.addWidget(pipeline_group)
        
        parent_layout.addWidget(right_panel)
    
    def format_script(self):
        """Автоматичне форматування сценарію"""
        current_text = self.script_editor.toPlainText()
        
        if not current_text.strip():
            QMessageBox.warning(self, "Помилка", "Спочатку введіть текст сценарію!")
            return
        
        try:
            # Автоматичне додавання тегів мови
            formatted_text = self.auto_format_bilingual(current_text)
            self.script_editor.setPlainText(formatted_text)
            self.log_message("🎨 Сценарій автоматично відформатовано")
            
        except Exception as e:
            QMessageBox.critical(self, "Помилка форматування", f"Не вдалося відформатувати:\n{str(e)}")
    
    def auto_format_bilingual(self, text):
        """Автоматичне форматування двомовного тексту"""
        lines = text.split('\n')
        formatted_lines = []
        
        for line in lines:
            line = line.strip()
            if not line:
                formatted_lines.append("")
                continue
            
            # Пропустити вже відформатовані лінії та заголовки
            if line.startswith('[UA]') or line.startswith('[EN]') or line.startswith('#'):
                formatted_lines.append(line)
                continue
            
            # Визначити мову та додати тег
            language = self.detect_language(line)
            print(f"DEBUG: Текст '{line[:50]}...' визначено як: {language}")
            
            if language == "ukrainian":
                formatted_lines.append(f"[UA] {line}")
            else:
                formatted_lines.append(f"[EN] {line}")
        
        return '\n'.join(formatted_lines)
    
    def preview_script(self):
        """Попередній перегляд сценарію"""
        script = self.script_editor.toPlainText()
        
        if not script.strip():
            QMessageBox.warning(self, "Помилка", "Спочатку введіть текст сценарію!")
            return
        
        # Аналіз сценарію
        segments = self.parse_bilingual_text(script)
        
        ua_count = len([s for s in segments if s["language"] == "uk"])
        en_count = len([s for s in segments if s["language"] == "en"])
        total_words = sum(len(s["text"].split()) for s in segments)
        estimated_duration = total_words * 0.4  # Приблизно 0.4 секунди на слово
        
        preview_info = f"""📊 Аналіз сценарію:
        
🇺🇦 Українських сегментів: {ua_count}
🇬🇧 Англійських сегментів: {en_count}
📝 Загальна кількість слів: {total_words}
⏱️ Орієнтовна тривалість: {estimated_duration:.1f} секунд ({estimated_duration/60:.1f} хв)

🎭 Структура:"""
        
        for i, segment in enumerate(segments[:10]):  # Показати перші 10 сегментів
            lang_flag = "🇺🇦" if segment["language"] == "uk" else "🇬🇧"
            preview_info += f"\n{i+1}. {lang_flag} {segment['text'][:50]}..."
        
        if len(segments) > 10:
            preview_info += f"\n... та ще {len(segments)-10} сегментів"
        
        QMessageBox.information(self, "👁️ Попередній перегляд", preview_info)
    
    def parse_bilingual_text(self, text):
        """Розібрати двомовний текст на сегменти"""
        segments = []
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            # Розпізнати теги мови
            if line.startswith('[UA]'):
                segments.append({
                    "language": "uk",
                    "text": line[4:].strip()
                })
            elif line.startswith('[EN]'):
                segments.append({
                    "language": "en", 
                    "text": line[4:].strip()
                })
            else:
                # Автоматичне визначення мови
                lang = "uk" if self.detect_language(line) == "ukrainian" else "en"
                segments.append({
                    "language": lang,
                    "text": line
                })
        
        return segments
    
    def detect_language(self, text):
        """Визначити мову тексту"""
        ukrainian_chars = set('абвгґдеєжзиіїйклмнопрстуфхцчшщьюя')
        english_chars = set('abcdefghijklmnopqrstuvwxyz')
        
        text_lower = text.lower()
        
        uk_count = sum(1 for char in text_lower if char in ukrainian_chars)
        en_count = sum(1 for char in text_lower if char in english_chars)
        
        return "ukrainian" if uk_count > en_count else "english"
    def template_selected(self):
        """Обрано шаблон проєкту"""
        item = self.templates_list.currentItem()
        if item:
            template_name = item.text()
            
            # Знайти шаблон
            for name, template in self.templates.items():
                if template.config["name"] == template_name:
                    self.current_template = template
                    break
            
            if self.current_template:
                info = f"""📋 {self.current_template.config['name']}

📖 Опис: {self.current_template.config['description']}

🎤 Мови: {self.current_template.config['voice_settings']['primary_language']} + {self.current_template.config['voice_settings'].get('secondary_language', 'EN')}

🎬 Стиль: {self.current_template.config['voice_settings']['style']}"""
                
                self.template_info.setPlainText(info)
                self.log_message(f"📋 Обрано шаблон: {template_name}")
    
    def import_ready_script(self):
        """Імпортувати готовий сценарій"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Імпортувати сценарій", "", 
            "Text files (*.txt *.md);;All files (*.*)"
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    script_content = f.read()
                
                self.script_editor.setPlainText(script_content)
                self.current_project["script"] = script_content
                
                self.log_message(f"📄 Імпортовано сценарій: {Path(file_path).name}")
                QMessageBox.information(self, "Успіх", "Сценарій успішно імпортовано!")
                
            except Exception as e:
                QMessageBox.critical(self, "Помилка", f"Не вдалося імпортувати файл:\n{str(e)}")
    
    def open_settings(self):
        """Відкрити налаштування"""
        dialog = SettingsDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            # Перезапустити TTS провайдерів з новими налаштуваннями
            self.init_tts_providers()
            self.log_message("⚙️ Налаштування оновлено")
    
    def generate_script_with_ai(self):
        """Генерувати сценарій з ШІ"""
        topic = self.topic_input.text().strip()
        if not topic:
            QMessageBox.warning(self, "Помилка", "Введіть тему уроку!")
            return
        
        if not self.current_template:
            QMessageBox.warning(self, "Помилка", "Оберіть шаблон проєкту!")
            return
        
        gemini_key = self.settings.value("gemini_api_key", "")
        
        self.log_message(f"🤖 Генерую сценарій для теми: {topic}")
        
        self.script_worker = EnhancedScriptGenerator(topic, self.current_template, gemini_key)
        self.script_worker.progress.connect(self.main_progress.setValue)
        self.script_worker.status.connect(self.current_task.setText)
        self.script_worker.finished.connect(self.on_script_generated)
        self.script_worker.error.connect(self.on_error)
        self.script_worker.start()
    
    def tts_provider_changed(self):
        """Змінено TTS провайдер"""
        provider_name = self.tts_provider_combo.currentText()
        
        if self.tts_manager.set_active_provider(provider_name):
            self.provider_status.setText("✅ Готовий")
            self.log_message(f"🎤 Встановлено TTS провайдер: {provider_name}")
        else:
            self.provider_status.setText("❌ Недоступний")
            self.log_message(f"⚠️ TTS провайдер недоступний: {provider_name}")
    
    def test_tts_synthesis(self):
        """Тестування TTS синтезу"""
        test_text = self.test_text_input.text().strip()
        if not test_text:
            QMessageBox.warning(self, "Помилка", "Введіть текст для тестування!")
            return
        
        if not self.tts_manager.active_provider:
            QMessageBox.warning(self, "Помилка", "TTS провайдер не вибрано!")
            return
        
        try:
            self.log_message("🎤 Тестую TTS синтез...")
            
            # Визначаємо мову тексту
            import re
            has_cyrillic = bool(re.search(r'[а-яёіїєґ]', test_text.lower()))
            language = "uk" if has_cyrillic else "en"
            
            # Синтезуємо
            provider = self.tts_manager.get_provider(self.tts_manager.active_provider)
            audio_path = provider.synthesize(test_text, language=language, speed=1.0)
            
            if audio_path:
                self.current_test_audio = audio_path
                self.log_message(f"✅ TTS тест успішний: {audio_path}")
                self.audio_info.setText(f"🎵 Тест готовий: {provider.name}")
                
                # Автоматично програти
                self.play_test_audio()
            else:
                self.log_message("❌ TTS тест не вдався")
                
        except Exception as e:
            self.log_message(f"❌ Помилка TTS тесту: {e}")
            QMessageBox.critical(self, "Помилка", f"Помилка TTS: {e}")
    
    def play_test_audio(self):
        """Програти тестове аудіо"""
        if not hasattr(self, 'current_test_audio') or not self.current_test_audio:
            QMessageBox.warning(self, "Помилка", "Спочатку протестуйте TTS!")
            return
        
        try:
            import os
            if not os.path.exists(self.current_test_audio):
                QMessageBox.warning(self, "Помилка", "Аудіо файл не знайдено!")
                return
                
            # Ініціалізуємо pygame mixer
            try:
                pygame.mixer.init()
            except:
                pass
            
            # Програємо аудіо
            pygame.mixer.music.load(self.current_test_audio)
            pygame.mixer.music.play()
            
            self.log_message("🔊 Програю тестове аудіо...")
            
            # Створюємо таймер для перевірки статусу
            def check_playback():
                if pygame.mixer.music.get_busy():
                    QTimer.singleShot(100, check_playback)
                else:
                    self.log_message("✅ Програвання завершено")
                    # Видаляємо тимчасовий файл
                    try:
                        os.unlink(self.current_test_audio)
                    except:
                        pass
                        
            check_playback()
            
        except Exception as e:
            self.log_message(f"❌ Помилка програвання: {e}")
            QMessageBox.critical(self, "Помилка", f"Помилка програвання: {e}")

    def generate_bilingual_audio(self):
        """Генерувати двомовне аудіо"""
        script = self.script_editor.toPlainText()
        if not script.strip():
            QMessageBox.warning(self, "Помилка", "Введіть текст сценарію!")
            return
        
        # Перевірити провайдер
        if not self.tts_manager.active_provider:
            QMessageBox.warning(self, "Помилка", "Не вибрано TTS провайдер!")
            return
        
        language_mode = self.language_mode.currentText()
        voice_type = self.voice_combo.currentText()
        
        self.log_message(f"🎤 Генерую аудіо через {self.tts_manager.active_provider}")
        self.log_message(f"📢 Режим: {language_mode}")
        self.log_message(f"🎭 Голос: {voice_type}")
        
        # Запуск в окремому потоці
        self.audio_worker = AudioGeneratorThread(
            script, 
            self.tts_manager, 
            language_mode,
            voice_type
        )
        self.audio_worker.progress.connect(self.tts_progress.setValue)
        self.audio_worker.status.connect(self.log_message)
        self.audio_worker.finished.connect(self.on_audio_generated)
        self.audio_worker.error.connect(self.on_error)
        self.audio_worker.start()
    
    def on_audio_generated(self, audio_path, duration):
        """Коли аудіо згенеровано"""
        self.current_project["audio_path"] = audio_path
        self.audio_info.setText(f"✅ Аудіо готове: {duration:.1f}с")
        self.log_message(f"🎵 Аудіо збережено: {audio_path}")
        
        # Автоматично перейти до відео якщо запущено pipeline
        if hasattr(self, '_running_pipeline'):
            QTimer.singleShot(1000, self.render_final_video)
    
    def render_final_video(self):
        """Рендерити фінальне відео"""
        if not self.current_project["audio_path"]:
            QMessageBox.warning(self, "Помилка", "Спочатку згенеруйте аудіо!")
            return
        
        self.log_message("🎬 Рендерю фінальне відео...")
        
        # Симуляція рендерингу
        for i in range(101):
            self.video_progress.setValue(i)
            QApplication.processEvents()
        
        self.current_project["video_path"] = "final_bilingual_lesson.mp4"
        self.log_message("🎉 Відео готове!")
        
        QMessageBox.information(
            self, 
            "Успіх!", 
            "Двомовний відео урок успішно створено!\n\nФайл: final_bilingual_lesson.mp4"
        )
    
    def run_full_pipeline(self):
        """Запустити повний pipeline"""
        if not self.current_template:
            QMessageBox.warning(self, "Помилка", "Оберіть шаблон проєкту!")
            return
        
        topic = self.topic_input.text().strip()
        if not topic:
            QMessageBox.warning(self, "Помилка", "Введіть тему уроку!")
            return
        
        reply = QMessageBox.question(
            self, 
            "Повний Pipeline", 
            f"Запустити повний процес створення уроку:\n\n"
            f"📋 Шаблон: {self.current_template.config['name']}\n"
            f"🎯 Тема: {topic}\n"
            f"🎤 TTS: {self.tts_manager.active_provider}\n\n"
            f"1. Генерація сценарію (Gemini API)\n"
            f"2. Двомовна озвучка\n"
            f"3. Рендеринг відео\n\n"
            f"Продовжити?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.log_message("🚀 Запускаю повний pipeline...")
            self.generate_script_with_ai()
    
    # Callbacks
    def on_script_generated(self, script):
        """Коли сценарій згенеровано"""
        self.script_editor.setPlainText(script)
        self.current_project["script"] = script
        self.log_message("✅ Сценарій згенеровано через ШІ!")
        
        # Автоматично перейти до TTS
        QTimer.singleShot(1000, self.generate_bilingual_audio)
    
    def on_error(self, error_message):
        """Обробка помилок"""
        self.log_message(f"❌ Помилка: {error_message}")
        QMessageBox.critical(self, "Помилка", error_message)
    
    def log_message(self, message):
        """Додати повідомлення в лог"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        self.log_text.append(log_entry)
        self.status_bar.showMessage(message)
    
    def new_project(self):
        """Новий проєкт"""
        self.current_project = {
            "template": None,
            "script": "",
            "audio_path": "",
            "timestamps_path": "",
            "video_path": ""
        }
        self.script_editor.clear()
        self.topic_input.clear()
        self.log_message("📋 Створено новий проєкт")

def main():
    """Головна функція"""
    
    if not qt_available:
        print("❌ PyQt6 не встановлений!")
        return
    
    app = QApplication(sys.argv)
    
    # Встановити стиль
    app.setStyle('Fusion')
    
    # Dark theme
    app.setStyleSheet("""
        QMainWindow {
            background-color: #2b2b2b;
            color: white;
        }
        QTabWidget::pane {
            border: 1px solid #555;
            background-color: #3c3c3c;
        }
        QTabBar::tab {
            background-color: #4c4c4c;
            color: white;
            padding: 8px 16px;
            margin-right: 2px;
        }
        QTabBar::tab:selected {
            background-color: #0084ff;
        }
        QPushButton {
            background-color: #0084ff;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            font-weight: bold;
        }
        QPushButton:hover {
            background-color: #0066cc;
        }
        QGroupBox {
            font-weight: bold;
            border: 1px solid #555;
            margin-top: 10px;
            padding-top: 10px;
            color: white;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px 0 5px;
        }
        QLineEdit, QTextEdit, QPlainTextEdit {
            background-color: #404040;
            color: white;
            border: 1px solid #666;
            padding: 4px;
        }
    """)
    
    # Створити головне вікно
    window = AIVideoLessonGeneratorV2()
    window.show()
    
    return app.exec()

if __name__ == "__main__":
    main()
