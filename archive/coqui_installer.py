"""
🎤 COQUI TTS INSTALLER & WORKSHOP
===============================

Локальна установка найкращого TTS на рівні ElevenLabs
"""

import subprocess
import sys
import os

def install_coqui_tts():
    """Встановлює Coqui TTS"""
    print("🚀 ВСТАНОВЛЕННЯ COQUI TTS...")
    print("=" * 50)
    
    try:
        # Встановлення TTS
        print("📦 Встановлюю TTS...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'TTS'])
        
        # Встановлення додаткових залежностей
        print("📦 Встановлюю додаткові залежності...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'torch', 'torchaudio'])
        
        print("✅ Coqui TTS встановлено успішно!")
        
        # Тестування
        print("\n🧪 ТЕСТУВАННЯ COQUI TTS...")
        test_coqui_tts()
        
    except Exception as e:
        print(f"❌ Помилка встановлення: {e}")

def test_coqui_tts():
    """Тестує Coqui TTS"""
    try:
        from TTS.api import TTS
        
        print("🎯 Доступні моделі Coqui TTS:")
        
        # Список найкращих моделей
        models = [
            "tts_models/en/ljspeech/tacotron2-DDC",
            "tts_models/en/ljspeech/glow-tts",
            "tts_models/en/ljspeech/speedy-speech",
            "tts_models/multilingual/multi-dataset/xtts_v2"  # Найкращий!
        ]
        
        for model in models:
            print(f"  • {model}")
        
        # Тестування XTTS v2 (найкращий)
        print(f"\n🚀 Тестування XTTS v2...")
        
        # Ініціалізація
        tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2", gpu=False)
        
        # Тестовий синтез
        test_text = "Hello! This is a test of Coqui TTS. Привіт, це тест озвучки!"
        output_path = "test_coqui_output.wav"
        
        tts.tts_to_file(
            text=test_text,
            file_path=output_path
        )
        
        print(f"✅ Тестовий файл створено: {output_path}")
        print("🎵 Спробуйте відтворити файл!")
        
        return True
        
    except Exception as e:
        print(f"❌ Помилка тестування: {e}")
        return False

def create_coqui_workshop():
    """Створює workshop для Coqui TTS"""
    
    workshop_code = '''"""
🎤 COQUI TTS WORKSHOP - ЛОКАЛЬНИЙ КОНКУРЕНТ ELEVENLABS
====================================================
"""

import sys
import os
import tempfile
import time
from pathlib import Path

try:
    from TTS.api import TTS
    coqui_available = True
except ImportError:
    coqui_available = False

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QHBoxLayout,
    QWidget, QPushButton, QLabel, QTextEdit, QComboBox,
    QSlider, QLineEdit, QGroupBox, QProgressBar, QMessageBox
)
from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtGui import QFont

import pygame

class CoquiTTSEngine:
    """Coqui TTS Engine"""
    
    def __init__(self):
        if not coqui_available:
            raise ImportError("Coqui TTS не встановлений!")
        
        self.models = {
            "XTTS v2 (Multi)": "tts_models/multilingual/multi-dataset/xtts_v2",
            "Tacotron2 (EN)": "tts_models/en/ljspeech/tacotron2-DDC", 
            "GlowTTS (EN)": "tts_models/en/ljspeech/glow-tts",
            "SpeedySpeech (EN)": "tts_models/en/ljspeech/speedy-speech"
        }
        
        self.current_model = None
        self.tts = None
        
        # Ініціалізація pygame
        pygame.mixer.init()
    
    def load_model(self, model_name):
        """Завантажує модель TTS"""
        try:
            model_path = self.models[model_name]
            print(f"🔄 Завантаження моделі: {model_path}")
            
            self.tts = TTS(model_path, gpu=False)
            self.current_model = model_name
            
            return True, f"✅ Модель {model_name} завантажена"
            
        except Exception as e:
            return False, f"❌ Помилка завантаження: {e}"
    
    def synthesize(self, text, speaker=None, language=None):
        """Синтезує мову"""
        if not self.tts:
            return None, "Модель не завантажена"
        
        try:
            # Створення тимчасового файлу
            temp_file = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
            temp_file.close()
            
            # Синтез
            if "XTTS" in self.current_model:
                # Для XTTS можна вказати мову
                self.tts.tts_to_file(
                    text=text,
                    file_path=temp_file.name,
                    language=language or "en"
                )
            else:
                # Для інших моделей
                self.tts.tts_to_file(
                    text=text,
                    file_path=temp_file.name
                )
            
            return temp_file.name, "✅ Синтез успішний"
            
        except Exception as e:
            return None, f"❌ Помилка синтезу: {e}"
    
    def play_audio(self, file_path):
        """Відтворює аудіо"""
        try:
            pygame.mixer.music.load(file_path)
            pygame.mixer.music.play()
            return True
        except Exception as e:
            print(f"Помилка відтворення: {e}")
            return False

class CoquiSynthWorker(QThread):
    """Робочий потік для синтезу"""
    
    finished = pyqtSignal(str, str)  # file_path, message
    error = pyqtSignal(str)  # error_message
    progress = pyqtSignal(str)  # progress_message
    
    def __init__(self, engine, text, model, language):
        super().__init__()
        self.engine = engine
        self.text = text
        self.model = model
        self.language = language
    
    def run(self):
        try:
            # Завантаження моделі
            self.progress.emit(f"🔄 Завантаження {self.model}...")
            success, message = self.engine.load_model(self.model)
            
            if not success:
                self.error.emit(message)
                return
            
            # Синтез
            self.progress.emit("🎤 Синтез мови...")
            file_path, synth_message = self.engine.synthesize(
                self.text, 
                language=self.language
            )
            
            if file_path:
                self.finished.emit(file_path, synth_message)
            else:
                self.error.emit(synth_message)
                
        except Exception as e:
            self.error.emit(f"❌ Критична помилка: {e}")

class CoquiTTSWorkshop(QMainWindow):
    """Головне вікно Coqui TTS Workshop"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🎤 COQUI TTS WORKSHOP - ЛОКАЛЬНИЙ ELEVENLABS")
        self.setGeometry(100, 100, 1000, 700)
        
        if not coqui_available:
            QMessageBox.critical(self, "Помилка", "Coqui TTS не встановлений!\\nВикористайте: pip install TTS")
            sys.exit(1)
        
        self.engine = CoquiTTSEngine()
        self.current_audio_file = None
        self.worker = None
        
        self.create_ui()
    
    def create_ui(self):
        """Створення інтерфейсу"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout(central_widget)
        
        # Заголовок
        title = QLabel("🎤 COQUI TTS - ЛОКАЛЬНИЙ КОНКУРЕНТ ELEVENLABS")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #E91E63; margin: 10px; text-align: center;")
        layout.addWidget(title)
        
        # Вибір моделі
        model_group = QGroupBox("🤖 ВИБІР МОДЕЛІ TTS")
        model_layout = QVBoxLayout(model_group)
        
        self.model_combo = QComboBox()
        self.model_combo.addItems(list(self.engine.models.keys()))
        self.model_combo.setCurrentText("XTTS v2 (Multi)")
        model_layout.addWidget(self.model_combo)
        
        # Інформація про моделі
        model_info = QLabel("""
🥇 XTTS v2 (Multi) - Найкращий! Підтримує мови + емоції
🥈 Tacotron2 (EN) - Класична висока якість
🥉 GlowTTS (EN) - Швидкий та якісний
⚡ SpeedySpeech (EN) - Найшвидший
        """)
        model_info.setStyleSheet("color: #666; font-size: 10px;")
        model_layout.addWidget(model_info)
        
        layout.addWidget(model_group)
        
        # Налаштування
        settings_group = QGroupBox("⚙️ НАЛАШТУВАННЯ")
        settings_layout = QHBoxLayout(settings_group)
        
        self.language_combo = QComboBox()
        self.language_combo.addItems(["en - English", "uk - Ukrainian", "ru - Russian", "de - German", "fr - French"])
        settings_layout.addWidget(QLabel("Мова:"))
        settings_layout.addWidget(self.language_combo)
        
        layout.addWidget(settings_group)
        
        # Текст для синтезу
        text_group = QGroupBox("📝 ТЕКСТ ДЛЯ СИНТЕЗУ")
        text_layout = QVBoxLayout(text_group)
        
        self.text_input = QTextEdit()
        self.text_input.setPlaceholderText("Введіть текст для озвучування...\\n\\nПриклади:\\n- Hello! This is amazing quality!\\n- Привіт! Це дивовижна якість!\\n- Mixed text with emotions and excitement!")
        self.text_input.setMaximumHeight(150)
        text_layout.addWidget(self.text_input)
        
        # Швидкі тексти
        quick_layout = QHBoxLayout()
        
        quick_en_btn = QPushButton("🇺🇸 English тест")
        quick_en_btn.clicked.connect(lambda: self.text_input.setPlainText("Hello! This is Coqui TTS with amazing quality that rivals ElevenLabs!"))
        quick_layout.addWidget(quick_en_btn)
        
        quick_uk_btn = QPushButton("🇺🇦 Ukrainian тест")  
        quick_uk_btn.clicked.connect(lambda: self.text_input.setPlainText("Привіт! Це Coqui TTS з дивовижною якістю що конкурує з ElevenLabs!"))
        quick_layout.addWidget(quick_uk_btn)
        
        quick_mixed_btn = QPushButton("🌍 Mixed тест")
        quick_mixed_btn.clicked.connect(lambda: self.text_input.setPlainText("Hello world! Привіт світ! This is multilingual synthesis!"))
        quick_layout.addWidget(quick_mixed_btn)
        
        text_layout.addLayout(quick_layout)
        layout.addWidget(text_group)
        
        # Кнопки управління
        controls_layout = QHBoxLayout()
        
        self.synthesize_btn = QPushButton("🎤 СИНТЕЗУВАТИ")
        self.synthesize_btn.setStyleSheet("""
            QPushButton {
                background-color: #E91E63;
                color: white;
                font-weight: bold;
                padding: 15px;
                border-radius: 8px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #C2185B;
            }
        """)
        self.synthesize_btn.clicked.connect(self.synthesize_speech)
        controls_layout.addWidget(self.synthesize_btn)
        
        self.play_btn = QPushButton("▶️ ГРАТИ")
        self.play_btn.clicked.connect(self.play_audio)
        self.play_btn.setEnabled(False)
        controls_layout.addWidget(self.play_btn)
        
        self.save_btn = QPushButton("💾 ЗБЕРЕГТИ")
        self.save_btn.clicked.connect(self.save_audio)
        self.save_btn.setEnabled(False)
        controls_layout.addWidget(self.save_btn)
        
        layout.addLayout(controls_layout)
        
        # Прогрес
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        # Лог
        log_group = QGroupBox("📋 ЛОГ РЕЗУЛЬТАТІВ")
        log_layout = QVBoxLayout(log_group)
        
        self.log_display = QTextEdit()
        self.log_display.setMaximumHeight(200)
        self.log_display.setReadOnly(True)
        log_layout.addWidget(self.log_display)
        
        layout.addWidget(log_group)
        
        # Привітання
        self.add_log("🎤 COQUI TTS WORKSHOP запущено!")
        self.add_log("✅ Локальний TTS конкурент ElevenLabs готовий")
        self.add_log("💡 Виберіть модель, введіть текст та натисніть СИНТЕЗУВАТИ")
    
    def synthesize_speech(self):
        """Запуск синтезу мови"""
        text = self.text_input.toPlainText().strip()
        if not text:
            QMessageBox.warning(self, "Попередження", "Введіть текст для синтезу!")
            return
        
        model = self.model_combo.currentText()
        language = self.language_combo.currentText().split(" - ")[0]
        
        # Блокування кнопок
        self.synthesize_btn.setEnabled(False)
        self.play_btn.setEnabled(False)
        self.save_btn.setEnabled(False)
        
        # Показ прогресу
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)  # Невизначений прогрес
        
        # Логування
        self.add_log(f"🚀 Початок синтезу...")
        self.add_log(f"📋 Модель: {model}")
        self.add_log(f"🌍 Мова: {language}")
        self.add_log(f"📝 Текст: {text[:50]}...")
        
        # Запуск робочого потоку
        self.worker = CoquiSynthWorker(self.engine, text, model, language)
        self.worker.finished.connect(self.on_synthesis_finished)
        self.worker.error.connect(self.on_synthesis_error)
        self.worker.progress.connect(self.add_log)
        self.worker.start()
    
    def on_synthesis_finished(self, file_path, message):
        """Обробка успішного синтезу"""
        self.current_audio_file = file_path
        
        # Розблокування кнопок
        self.synthesize_btn.setEnabled(True)
        self.play_btn.setEnabled(True)
        self.save_btn.setEnabled(True)
        
        # Приховування прогресу
        self.progress_bar.setVisible(False)
        
        # Логування
        self.add_log(message)
        self.add_log(f"💾 Файл створено: {file_path}")
        
        # Автоматичне відтворення
        self.play_audio()
    
    def on_synthesis_error(self, error_message):
        """Обробка помилки синтезу"""
        # Розблокування кнопок
        self.synthesize_btn.setEnabled(True)
        
        # Приховування прогресу
        self.progress_bar.setVisible(False)
        
        # Логування
        self.add_log(error_message)
        
        QMessageBox.critical(self, "Помилка", error_message)
    
    def play_audio(self):
        """Відтворення аудіо"""
        if not self.current_audio_file:
            return
        
        success = self.engine.play_audio(self.current_audio_file)
        if success:
            self.add_log("▶️ Відтворення аудіо...")
        else:
            self.add_log("❌ Помилка відтворення")
    
    def save_audio(self):
        """Збереження аудіо"""
        if not self.current_audio_file:
            return
        
        from PyQt6.QtWidgets import QFileDialog
        
        save_path, _ = QFileDialog.getSaveFileName(
            self, "Зберегти аудіо", 
            f"coqui_tts_{int(time.time())}.wav",
            "Audio files (*.wav);;All files (*.*)"
        )
        
        if save_path:
            try:
                import shutil
                shutil.copy2(self.current_audio_file, save_path)
                self.add_log(f"💾 Збережено: {save_path}")
            except Exception as e:
                self.add_log(f"❌ Помилка збереження: {e}")
    
    def add_log(self, message):
        """Додає повідомлення до логу"""
        timestamp = time.strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] {message}"
        self.log_display.append(formatted_message)
        print(formatted_message)

def main():
    """Головна функція"""
    app = QApplication(sys.argv)
    
    workshop = CoquiTTSWorkshop()
    workshop.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
'''
    
    # Збереження файлу
    with open("coqui_tts_workshop.py", "w", encoding="utf-8") as f:
        f.write(workshop_code)
    
    print("✅ Coqui TTS Workshop створено: coqui_tts_workshop.py")

if __name__ == "__main__":
    print("🎤 COQUI TTS - ЛОКАЛЬНА АЛЬТЕРНАТИВА ELEVENLABS")
    print("=" * 55)
    
    choice = input("\\nВиберіть дію:\\n1. Встановити Coqui TTS\\n2. Створити Workshop\\n3. Все разом\\n\\nВведіть номер (1-3): ")
    
    if choice == "1":
        install_coqui_tts()
    elif choice == "2":
        create_coqui_workshop()
    elif choice == "3":
        install_coqui_tts()
        create_coqui_workshop()
    else:
        print("❌ Невірний вибір!")
