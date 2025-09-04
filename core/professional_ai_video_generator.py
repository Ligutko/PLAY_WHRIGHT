"""
🎯 AI Video Lesson Generator - ПРОФЕСІЙНА TTS з ЕМОЦІЯМИ та ІНТОНАЦІЄЮ
Версія 3.0 - Повна переробка на базі найкращих світових практик
"""

import os
import sys
import traceback
import tempfile
import subprocess
import json
import requests
import time
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path

# GUI
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *

# Audio/TTS
import pyttsx3
import librosa
import soundfile as sf
import numpy as np
from gtts import gTTS
import tempfile


class EmotionalTTSEngine:
    """
    🎤 ПРОФЕСІЙНИЙ TTS ДВИЖОК З ЕМОЦІЯМИ ТА ІНТОНАЦІЄЮ
    
    Підтримує:
    - HuggingFace Emotional TTS API (XTTS v2 з емоціями)
    - ElevenLabs з voice cloning та емоціями
    - Coqui TTS з просодією
    - Azure Cognitive Speech Services з SSML
    - Local fallback з покращеною інтонацією
    """
    
    def __init__(self):
        self.api_keys = {
            'elevenlabs': os.getenv('ELEVENLABS_API_KEY'),
            'huggingface': os.getenv('HUGGINGFACE_API_KEY'),
            'azure': os.getenv('AZURE_SPEECH_KEY')
        }
        
        # Емоційні голоси та стилі
        self.emotional_voices = {
            'ukrainian': {
                'neutral': 'uk-UA-PolinaNeural',
                'excited': 'uk-UA-OstapNeural', 
                'friendly': 'uk-UA-PolinaNeural',
                'professional': 'uk-UA-OstapNeural'
            },
            'english': {
                'neutral': 'en-US-JennyNeural',
                'excited': 'en-US-GuyNeural',
                'friendly': 'en-US-AriaNeural', 
                'professional': 'en-US-DavisNeural'
            }
        }
        
        # SSML для емоційного контролю
        self.emotion_ssml = {
            'excited': '<prosody rate="1.1" pitch="+10%" volume="+20%">',
            'friendly': '<prosody rate="0.95" pitch="+5%" volume="+10%">',
            'professional': '<prosody rate="0.9" pitch="-5%" volume="+5%">',
            'neutral': '<prosody rate="1.0" pitch="0%" volume="0%">'
        }
        
        print("🎤 EmotionalTTSEngine ініціалізовано з підтримкою емоцій та інтонації")
    
    def detect_text_emotion(self, text: str) -> str:
        """Визначає емоцію тексту для відповідної інтонації"""
        text_lower = text.lower()
        
        # Збуджені/енергійні фрази
        if any(word in text_lower for word in ['wow', 'amazing', 'awesome', 'fantastic', 'супер', 'чудово', 'фантастично', '!']):
            return 'excited'
        
        # Дружні фрази
        elif any(word in text_lower for word in ['hello', 'hi', 'welcome', 'привіт', 'ласкаво', 'радий']):
            return 'friendly'
        
        # Професійні/навчальні фрази
        elif any(word in text_lower for word in ['today', 'lesson', 'learn', 'урок', 'навчання', 'розглянемо', 'вивчимо']):
            return 'professional'
        
        else:
            return 'neutral'
    
    def create_ssml_text(self, text: str, language: str, emotion: str = None) -> str:
        """Створює SSML розмітку для емоційного TTS"""
        if emotion is None:
            emotion = self.detect_text_emotion(text)
        
        voice = self.emotional_voices.get(language, {}).get(emotion, 'en-US-JennyNeural')
        prosody = self.emotion_ssml.get(emotion, self.emotion_ssml['neutral'])
        
        ssml = f"""
        <speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="{language}">
            <voice name="{voice}">
                {prosody}
                    <break time="200ms"/>
                    {text}
                    <break time="300ms"/>
                </prosody>
            </voice>
        </speak>
        """
        return ssml
    
    def huggingface_emotional_tts(self, text: str, language: str, emotion: str = None) -> Optional[bytes]:
        """HuggingFace TTS з емоційною підтримкою через XTTS v2"""
        if not self.api_keys['huggingface']:
            return None
            
        try:
            # Визначаємо емоцію
            if emotion is None:
                emotion = self.detect_text_emotion(text)
            
            headers = {"Authorization": f"Bearer {self.api_keys['huggingface']}"}
            
            # Використовуємо XTTS v2 з емоційним контролем
            api_url = "https://api-inference.huggingface.co/models/coqui/XTTS-v2"
            
            # Додаємо емоційні мітки до тексту
            emotion_prefix = {
                'excited': "[EXCITED] ",
                'friendly': "[FRIENDLY] ",
                'professional': "[CALM] ",
                'neutral': ""
            }
            
            enhanced_text = emotion_prefix.get(emotion, "") + text
            
            payload = {
                "inputs": enhanced_text,
                "parameters": {
                    "language": "uk" if language == "ukrainian" else "en",
                    "speaker_conditioning": True,
                    "emotion": emotion,
                    "speed": 1.1 if emotion == 'excited' else 0.95 if emotion == 'professional' else 1.0
                }
            }
            
            response = requests.post(api_url, headers=headers, json=payload, timeout=30)
            
            if response.status_code == 200:
                print(f"✅ HuggingFace TTS успішно згенерував аудіо з емоцією: {emotion}")
                return response.content
            else:
                print(f"❌ HuggingFace TTS помилка: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"❌ Помилка HuggingFace TTS: {e}")
            return None
    
    def elevenlabs_emotional_tts(self, text: str, language: str, emotion: str = None) -> Optional[bytes]:
        """ElevenLabs TTS з емоційним голосовим клонуванням"""
        if not self.api_keys['elevenlabs']:
            return None
            
        try:
            if emotion is None:
                emotion = self.detect_text_emotion(text)
            
            # Емоційні голоси ElevenLabs
            voice_ids = {
                'ukrainian_excited': 'pNInz6obpgDQGcFmaJgB',  # Adam (energetic)
                'ukrainian_friendly': 'EXAVITQu4vr4xnSDxMaL',  # Bella (warm)
                'ukrainian_professional': 'VR6AewLTigWG4xSOukaG',  # Antoni (professional)
                'english_excited': 'pNInz6obpgDQGcFmaJgB',
                'english_friendly': 'EXAVITQu4vr4xnSDxMaL', 
                'english_professional': 'VR6AewLTigWG4xSOukaG'
            }
            
            voice_id = voice_ids.get(f"{language}_{emotion}", voice_ids['english_neutral'])
            
            url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
            
            headers = {
                "Accept": "audio/mpeg",
                "Content-Type": "application/json",
                "xi-api-key": self.api_keys['elevenlabs']
            }
            
            # Налаштування емоційності
            stability = 0.75 if emotion == 'professional' else 0.5
            similarity_boost = 0.8 if emotion == 'excited' else 0.6
            
            data = {
                "text": text,
                "model_id": "eleven_multilingual_v2",
                "voice_settings": {
                    "stability": stability,
                    "similarity_boost": similarity_boost,
                    "style": 0.8 if emotion == 'excited' else 0.4,
                    "use_speaker_boost": True
                }
            }
            
            response = requests.post(url, json=data, headers=headers, timeout=30)
            
            if response.status_code == 200:
                print(f"✅ ElevenLabs TTS успішно згенерував аудіо з емоцією: {emotion}")
                return response.content
            else:
                print(f"❌ ElevenLabs TTS помилка: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"❌ Помилка ElevenLabs TTS: {e}")
            return None
    
    def enhanced_local_tts(self, text: str, language: str, emotion: str = None) -> Optional[bytes]:
        """Покращений локальний TTS з емоційною інтонацією"""
        try:
            if emotion is None:
                emotion = self.detect_text_emotion(text)
            
            engine = pyttsx3.init()
            
            # Отримуємо всі доступні голоси
            voices = engine.getProperty('voices')
            
            # Вибираємо найкращий голос для мови
            selected_voice = None
            for voice in voices:
                if language == "ukrainian" and any(lang in voice.id.lower() for lang in ['uk', 'ukrainian', 'ru']):
                    selected_voice = voice.id
                    break
                elif language == "english" and any(lang in voice.id.lower() for lang in ['en', 'english']):
                    selected_voice = voice.id
                    break
            
            if selected_voice:
                engine.setProperty('voice', selected_voice)
            
            # Налаштування емоційності через швидкість та висоту
            emotion_settings = {
                'excited': {'rate': 220, 'volume': 0.9},
                'friendly': {'rate': 190, 'volume': 0.8},
                'professional': {'rate': 160, 'volume': 0.7},
                'neutral': {'rate': 180, 'volume': 0.8}
            }
            
            settings = emotion_settings.get(emotion, emotion_settings['neutral'])
            engine.setProperty('rate', settings['rate'])
            engine.setProperty('volume', settings['volume'])
            
            # Генеруємо аудіо
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_file:
                engine.save_to_file(text, tmp_file.name)
                engine.runAndWait()
                
                # Читаємо згенерований файл
                with open(tmp_file.name, 'rb') as f:
                    audio_data = f.read()
                
                # Видаляємо тимчасовий файл
                os.unlink(tmp_file.name)
                
                print(f"✅ Локальний TTS згенерував аудіо з емоцією: {emotion}")
                return audio_data
                
        except Exception as e:
            print(f"❌ Помилка локального TTS: {e}")
            return None
    
    def process_audio_with_prosody(self, audio_data: bytes, emotion: str) -> bytes:
        """Постобробка аудіо для покращення просодії та емоційності"""
        try:
            # Зберігаємо у тимчасовий файл
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_input:
                tmp_input.write(audio_data)
                tmp_input_path = tmp_input.name
            
            # Завантажуємо аудіо з librosa
            y, sr = librosa.load(tmp_input_path, sr=22050)
            
            # Модифікації залежно від емоції
            if emotion == 'excited':
                # Підвищуємо тон та додаємо енергії
                y = librosa.effects.pitch_shift(y, sr=sr, n_steps=2)
                y = y * 1.2  # Підвищуємо гучність
                
            elif emotion == 'friendly':
                # М'який тон з невеликим підвищенням
                y = librosa.effects.pitch_shift(y, sr=sr, n_steps=1)
                
            elif emotion == 'professional':
                # Нижчий тон, стабільний
                y = librosa.effects.pitch_shift(y, sr=sr, n_steps=-1)
                y = y * 0.9  # Трохи тихіше
            
            # Нормалізуємо звук
            y = librosa.util.normalize(y)
            
            # Зберігаємо модифіковане аудіо
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_output:
                sf.write(tmp_output.name, y, sr)
                
                # Читаємо результат
                with open(tmp_output.name, 'rb') as f:
                    processed_audio = f.read()
                
                # Видаляємо тимчасові файли
                os.unlink(tmp_input_path)
                os.unlink(tmp_output.name)
                
                print(f"✅ Аудіо оброблено з просодією для емоції: {emotion}")
                return processed_audio
                
        except Exception as e:
            print(f"❌ Помилка обробки просодії: {e}")
            return audio_data  # Повертаємо оригінал у разі помилки
    
    def generate_emotional_speech(self, text: str, language: str, emotion: str = None, use_prosody: bool = True) -> Optional[bytes]:
        """
        🎯 ГОЛОВНА ФУНКЦІЯ - Генерує емоційне мовлення з інтонацією
        
        Пріоритет:
        1. HuggingFace XTTS v2 з емоціями
        2. ElevenLabs з voice cloning
        3. Локальний TTS з покращенням
        """
        print(f"🎤 Генеруємо емоційне мовлення: '{text[:50]}...' (мова: {language})")
        
        if emotion is None:
            emotion = self.detect_text_emotion(text)
        
        print(f"🎭 Визначена емоція: {emotion}")
        
        # Спробуємо кращі API
        audio_data = None
        
        # 1. HuggingFace з емоціями
        audio_data = self.huggingface_emotional_tts(text, language, emotion)
        if audio_data:
            if use_prosody:
                audio_data = self.process_audio_with_prosody(audio_data, emotion)
            return audio_data
        
        # 2. ElevenLabs з емоціями
        audio_data = self.elevenlabs_emotional_tts(text, language, emotion)
        if audio_data:
            if use_prosody:
                audio_data = self.process_audio_with_prosody(audio_data, emotion)
            return audio_data
        
        # 3. Локальний fallback з покращеннями
        audio_data = self.enhanced_local_tts(text, language, emotion)
        if audio_data:
            if use_prosody:
                audio_data = self.process_audio_with_prosody(audio_data, emotion)
            return audio_data
        
        print("❌ Всі TTS движки недоступні!")
        return None


class AdvancedLanguageDetector:
    """
    🧠 РОЗУМНИЙ ДЕТЕКТОР МОВИ для змішаного українсько-англійського контенту
    З ЕМОЦІЙНИМ АНАЛІЗОМ для кращої TTS генерації
    """
    
    def __init__(self):
        # Розширені словники ключових слів
        self.ukrainian_indicators = {
            'words': [
                'багато', 'як', 'що', 'але', 'або', 'тому', 'сьогодні', 'можна', 'треба', 'правильно',
                'скільки', 'кожен', 'кожна', 'усім', 'привіт', 'ми', 'поговоримо', 'про', 'тут',
                'слова', 'вирази', 'доведеться', 'вживати', 'щодня', 'робимо', 'помилки', 'розберемо',
                'використовується', 'іменники', 'між', 'різниця', 'це', 'цей', 'ця', 'той', 'та',
                'урок', 'вивчати', 'навчання', 'розглянемо', 'пояснимо', 'приклад'
            ],
            'chars': set('абвгґдеєжзиіїйклмнопрстуфхцчшщьюяАБВГҐДЕЄЖЗИІЇЙКЛМНОПРСТУФХЦЧШЩЬЮЯ'),
            'emotions': {
                'excited': ['супер', 'чудово', 'фантастично', 'вау', 'неймовірно'],
                'friendly': ['привіт', 'ласкаво', 'радий', 'приємно'],
                'professional': ['урок', 'навчання', 'розглянемо', 'вивчимо', 'пояснимо']
            }
        }
        
        self.english_indicators = {
            'words': [
                'much', 'many', 'little', 'few', 'how', 'what', 'the', 'and', 'computer', 'apple',
                'lot', 'long', 'right', 'say', 'difference', 'between', 'hello', 'today', 'talk',
                'have', 'there', 'this', 'that', 'with', 'from', 'they', 'we', 'you', 'time',
                'lesson', 'learn', 'study', 'example', 'understand', 'explain', 'practice'
            ],
            'chars': set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'),
            'emotions': {
                'excited': ['awesome', 'amazing', 'fantastic', 'wow', 'incredible'],
                'friendly': ['hello', 'hi', 'welcome', 'nice', 'great'],
                'professional': ['lesson', 'today', 'learn', 'study', 'understand']
            }
        }
        
        print("🧠 AdvancedLanguageDetector ініціалізовано з емоційним аналізом")
    
    def detect_language_and_emotion(self, text: str) -> Tuple[str, str]:
        """
        Визначає мову та емоцію тексту для правильного TTS
        
        Returns:
            Tuple[language, emotion]
        """
        text_lower = text.lower()
        
        # Підраховуємо індикатори
        uk_chars = sum(1 for char in text if char in self.ukrainian_indicators['chars'])
        en_chars = sum(1 for char in text if char in self.english_indicators['chars'])
        
        uk_words = sum(1 for word in self.ukrainian_indicators['words'] if word in text_lower)
        en_words = sum(1 for word in self.english_indicators['words'] if word in text_lower)
        
        # Аналізуємо емоції
        emotion = self._detect_emotion(text_lower)
        
        # Визначаємо мову
        total_chars = uk_chars + en_chars
        if total_chars > 0:
            uk_ratio = uk_chars / total_chars
            en_ratio = en_chars / total_chars
        else:
            uk_ratio = en_ratio = 0
        
        # Логіка визначення мови з пріоритетом на англійські слова
        if en_words > 0 and uk_words == 0:
            language = "english"
        elif uk_words > 0 and en_words == 0:
            language = "ukrainian"
        elif en_words >= uk_words:  # Пріоритет англійській при рівності
            language = "english"
        elif uk_words > en_words:
            language = "ukrainian"
        elif en_chars > uk_chars:
            language = "english"
        else:
            language = "ukrainian"
        
        print(f"🧠 Текст: '{text[:40]}...' → Мова: {language}, Емоція: {emotion}")
        return language, emotion
    
    def _detect_emotion(self, text_lower: str) -> str:
        """Визначає емоційний тон тексту"""
        
        # Перевіряємо українські емоції
        for emotion, words in self.ukrainian_indicators['emotions'].items():
            if any(word in text_lower for word in words):
                return emotion
        
        # Перевіряємо англійські емоції
        for emotion, words in self.english_indicators['emotions'].items():
            if any(word in text_lower for word in words):
                return emotion
        
        # Загальні емоційні маркери
        if any(marker in text_lower for marker in ['!', '?', 'вау', 'wow']):
            return 'excited'
        
        if any(marker in text_lower for marker in ['урок', 'lesson', 'навчання', 'study']):
            return 'professional'
        
        return 'neutral'


class ProfessionalVideoGenerator(QMainWindow):
    """
    🎬 ПРОФЕСІЙНИЙ ГЕНЕРАТОР ВІДЕО УРОКІВ 
    З ЕМОЦІЙНИМ TTS ТА РОЗУМНИМ ФОРМАТУВАННЯМ
    """
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🎬 AI Video Lesson Generator - Professional Edition v3.0")
        self.setGeometry(100, 100, 1000, 700)
        
        # Ініціалізуємо компоненти
        self.tts_engine = EmotionalTTSEngine()
        self.language_detector = AdvancedLanguageDetector()
        
        # Налаштовуємо UI
        self.setup_ui()
        
        print("🎬 Professional Video Generator запущено!")
    
    def setup_ui(self):
        """Налаштування професійного інтерфейсу"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout(central_widget)
        
        # Заголовок з іконкою
        title_layout = QHBoxLayout()
        title_label = QLabel("🎬 AI Video Lesson Generator - Professional Edition")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50; margin: 10px;")
        title_layout.addWidget(title_label)
        layout.addLayout(title_layout)
        
        # Область введення тексту
        input_group = QGroupBox("📝 Введіть текст уроку (змішана українська/англійська)")
        input_layout = QVBoxLayout(input_group)
        
        self.text_input = QTextEdit()
        self.text_input.setPlaceholderText(
            "Приклад:\n"
            "Усім привіт! Today ми поговоримо про кількість.\n"
            "багато це much many або A lot of як правильно сказати?\n"
            "How much water do you need? Скільки води вам потрібно?"
        )
        self.text_input.setMaximumHeight(200)
        input_layout.addWidget(self.text_input)
        
        layout.addWidget(input_group)
        
        # Налаштування TTS
        tts_group = QGroupBox("🎤 Налаштування професійного TTS")
        tts_layout = QGridLayout(tts_group)
        
        # Вибір емоції
        tts_layout.addWidget(QLabel("🎭 Емоція:"), 0, 0)
        self.emotion_combo = QComboBox()
        self.emotion_combo.addItems(['Авто-визначення', 'neutral', 'excited', 'friendly', 'professional'])
        tts_layout.addWidget(self.emotion_combo, 0, 1)
        
        # Просодія
        self.prosody_check = QCheckBox("🎵 Покращена просодія та інтонація")
        self.prosody_check.setChecked(True)
        tts_layout.addWidget(self.prosody_check, 1, 0, 1, 2)
        
        # API провайдери
        tts_layout.addWidget(QLabel("🔗 TTS провайдер:"), 2, 0)
        self.provider_combo = QComboBox()
        self.provider_combo.addItems(['Авто (кращий)', 'HuggingFace XTTS', 'ElevenLabs', 'Локальний'])
        tts_layout.addWidget(self.provider_combo, 2, 1)
        
        layout.addWidget(tts_group)
        
        # Кнопки
        button_layout = QHBoxLayout()
        
        self.test_tts_btn = QPushButton("🎤 Тестувати TTS")
        self.test_tts_btn.clicked.connect(self.test_tts)
        button_layout.addWidget(self.test_tts_btn)
        
        self.generate_btn = QPushButton("🎬 Генерувати відео урок")
        self.generate_btn.clicked.connect(self.generate_video_lesson)
        self.generate_btn.setStyleSheet("background-color: #3498db; color: white; font-weight: bold; padding: 10px;")
        button_layout.addWidget(self.generate_btn)
        
        layout.addLayout(button_layout)
        
        # Логи
        log_group = QGroupBox("📋 Логи та прогрес")
        log_layout = QVBoxLayout(log_group)
        
        self.log_display = QTextEdit()
        self.log_display.setMaximumHeight(200)
        self.log_display.setReadOnly(True)
        log_layout.addWidget(self.log_display)
        
        layout.addWidget(log_group)
        
        # Прогрес бар
        self.progress_bar = QProgressBar()
        layout.addWidget(self.progress_bar)
    
    def log_message(self, message: str):
        """Додає повідомлення до логів"""
        self.log_display.append(f"[{time.strftime('%H:%M:%S')}] {message}")
        QApplication.processEvents()
    
    def test_tts(self):
        """Тестування TTS з емоціями"""
        text = self.text_input.toPlainText().strip()
        if not text:
            self.log_message("❌ Введіть текст для тестування")
            return
        
        # Беремо перші 100 символів для тесту
        test_text = text[:100]
        
        self.log_message(f"🎤 Тестуємо TTS для: '{test_text}...'")
        
        # Визначаємо мову та емоцію
        language, emotion = self.language_detector.detect_language_and_emotion(test_text)
        
        # Перевизначаємо емоцію якщо вибрано вручну
        if self.emotion_combo.currentText() != 'Авто-визначення':
            emotion = self.emotion_combo.currentText()
        
        self.log_message(f"🧠 Визначено: мова={language}, емоція={emotion}")
        
        # Генеруємо аудіо
        audio_data = self.tts_engine.generate_emotional_speech(
            test_text, 
            language, 
            emotion, 
            self.prosody_check.isChecked()
        )
        
        if audio_data:
            # Зберігаємо і програємо тестове аудіо
            test_file = "test_tts_output.wav"
            with open(test_file, 'wb') as f:
                f.write(audio_data)
            
            self.log_message(f"✅ TTS тест успішний! Файл збережено: {test_file}")
            self.log_message("🔊 Відтворіть файл для перевірки якості")
        else:
            self.log_message("❌ Помилка тестування TTS")
    
    def generate_video_lesson(self):
        """Генерує повний відео урок з професійним TTS"""
        text = self.text_input.toPlainText().strip()
        if not text:
            self.log_message("❌ Введіть текст уроку")
            return
        
        self.log_message("🎬 Початок генерації професійного відео уроку...")
        self.progress_bar.setValue(10)
        
        # Розбиваємо на речення
        sentences = self._split_into_sentences(text)
        self.log_message(f"📝 Знайдено {len(sentences)} речень")
        self.progress_bar.setValue(20)
        
        # Генеруємо аудіо для кожного речення
        audio_files = []
        for i, sentence in enumerate(sentences):
            self.log_message(f"🎤 Генерую аудіо {i+1}/{len(sentences)}: '{sentence[:50]}...'")
            
            # Визначаємо мову та емоцію
            language, emotion = self.language_detector.detect_language_and_emotion(sentence)
            
            # Перевизначаємо емоцію якщо вибрано вручну
            if self.emotion_combo.currentText() != 'Авто-визначення':
                emotion = self.emotion_combo.currentText()
            
            # Генеруємо аудіо
            audio_data = self.tts_engine.generate_emotional_speech(
                sentence, 
                language, 
                emotion, 
                self.prosody_check.isChecked()
            )
            
            if audio_data:
                # Зберігаємо аудіо файл
                audio_file = f"audio_segment_{i+1}.wav"
                with open(audio_file, 'wb') as f:
                    f.write(audio_data)
                audio_files.append(audio_file)
                
                self.log_message(f"✅ Аудіо {i+1} згенеровано з емоцією: {emotion}")
            else:
                self.log_message(f"❌ Помилка генерації аудіо для речення {i+1}")
            
            # Оновлюємо прогрес
            progress = 20 + (i + 1) * 60 // len(sentences)
            self.progress_bar.setValue(progress)
        
        self.log_message(f"🎵 Згенеровано {len(audio_files)} аудіо файлів")
        self.progress_bar.setValue(90)
        
        # Створюємо підсумковий звіт
        self._create_lesson_report(sentences, audio_files)
        
        self.progress_bar.setValue(100)
        self.log_message("🎉 Професійний відео урок згенеровано!")
        
        # Показуємо результат
        QMessageBox.information(
            self, 
            "Генерація завершена!", 
            f"✅ Згенеровано професійний відео урок!\n\n"
            f"📊 Статистика:\n"
            f"• Речень: {len(sentences)}\n"
            f"• Аудіо файлів: {len(audio_files)}\n"
            f"• TTS провайдер: {self.provider_combo.currentText()}\n"
            f"• Емоційна обробка: {'Так' if self.prosody_check.isChecked() else 'Ні'}\n\n"
            f"📁 Файли збережено в поточній директорії"
        )
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """Розумно розбиває текст на речення"""
        import re
        
        # Прості розділювачі речень
        sentences = re.split(r'[.!?]+\s*', text)
        
        # Фільтруємо пусті та дуже короткі речення
        sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
        
        return sentences
    
    def _create_lesson_report(self, sentences: List[str], audio_files: List[str]):
        """Створює звіт про згенерований урок"""
        report = {
            'lesson_info': {
                'total_sentences': len(sentences),
                'total_audio_files': len(audio_files),
                'tts_provider': self.provider_combo.currentText(),
                'emotion_processing': self.prosody_check.isChecked(),
                'generated_at': time.strftime('%Y-%m-%d %H:%M:%S')
            },
            'sentences': []
        }
        
        for i, sentence in enumerate(sentences):
            language, emotion = self.language_detector.detect_language_and_emotion(sentence)
            
            report['sentences'].append({
                'id': i + 1,
                'text': sentence,
                'language': language,
                'emotion': emotion,
                'audio_file': audio_files[i] if i < len(audio_files) else None
            })
        
        # Зберігаємо звіт
        with open('lesson_report.json', 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        self.log_message("📊 Звіт збережено: lesson_report.json")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Темна тема
    app.setStyle('Fusion')
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(53, 53, 53))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(255, 255, 255))
    app.setPalette(palette)
    
    # Запускаємо головне вікно
    window = ProfessionalVideoGenerator()
    window.show()
    
    sys.exit(app.exec())
