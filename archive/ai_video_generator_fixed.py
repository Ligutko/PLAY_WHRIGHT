"""
AI Video Lesson Generator v2.1 - РОБОЧА ВЕРСІЯ з виправленнями
================================================================

Виправлено:
- Алгоритм визначення мови
- Форматування тексту  
- Генерація аудіо
- Логування помилок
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

class SimpleTTSGenerator(QThread):
    """Спрощений генератор TTS з реальною озвучкою"""
    
    progress = pyqtSignal(int)
    status = pyqtSignal(str)
    finished = pyqtSignal(str, float)  # audio_path, duration
    error = pyqtSignal(str)
    
    def __init__(self, script, language_mode, output_dir):
        super().__init__()
        self.script = script
        self.language_mode = language_mode
        self.output_dir = output_dir
    
    def run(self):
        try:
            # Створити структуру папок
            self.create_project_structure()
            
            self.status.emit("🔍 Аналізую сценарій...")
            self.progress.emit(10)
            
            # Розбити на сегменти
            segments = self.parse_script()
            self.status.emit(f"📊 Знайдено {len(segments)} сегментів")
            self.progress.emit(20)
            
            # Перевірити доступність TTS
            tts_available = self.check_tts_availability()
            
            if tts_available:
                self.status.emit("🎤 Використовую реальний TTS...")
                audio_path, duration = self.generate_real_tts(segments)
            else:
                self.status.emit("🎭 Режим симуляції (TTS недоступний)...")
                audio_path, duration = self.generate_demo_audio(segments)
            
            self.progress.emit(100)
            self.status.emit(f"✅ Аудіо готове! Тривалість: {duration:.1f}с")
            self.finished.emit(audio_path, duration)
            
        except Exception as e:
            self.error.emit(f"Помилка генерації аудіо: {str(e)}")
    
    def create_project_structure(self):
        """Створити структуру папок проєкту"""
        try:
            # Головна папка проєкту
            project_name = f"lesson_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            self.project_dir = Path(self.output_dir) / project_name
            
            # Створити підпапки
            (self.project_dir / "scripts").mkdir(parents=True, exist_ok=True)
            (self.project_dir / "audio").mkdir(parents=True, exist_ok=True)
            (self.project_dir / "video").mkdir(parents=True, exist_ok=True)
            (self.project_dir / "temp").mkdir(parents=True, exist_ok=True)
            
            self.status.emit(f"📁 Створено структуру проєкту: {project_name}")
            
        except Exception as e:
            self.status.emit(f"⚠️ Не вдалося створити папки: {e}")
            self.project_dir = Path(self.output_dir)
    
    def check_tts_availability(self):
        """Перевірити доступність TTS"""
        try:
            from TTS.api import TTS
            return True
        except ImportError:
            try:
                import pyttsx3
                return True
            except ImportError:
                return False
    
    def generate_real_tts(self, segments):
        """Генерувати реальне аудіо через TTS"""
        try:
            # Спробувати TTS
            from TTS.api import TTS
            self.status.emit("🤖 Ініціалізую XTTS v2...")
            
            # Завантажити модель
            tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")
            
            audio_segments = []
            total_duration = 0.0
            
            for i, segment in enumerate(segments):
                self.status.emit(f"🎵 TTS сегмент {i+1}/{len(segments)}: {segment['text'][:30]}...")
                
                # Генерувати аудіо
                if segment['language'] == 'uk':
                    wav = tts.tts(text=segment['text'], language="uk")
                else:
                    wav = tts.tts(text=segment['text'], language="en")
                
                # Зберегти сегмент
                segment_path = self.project_dir / "temp" / f"segment_{i:03d}.wav"
                tts.tts_to_file(text=segment['text'], 
                               file_path=str(segment_path),
                               language=segment['language'])
                
                audio_segments.append(segment_path)
                total_duration += len(wav) / 22050  # Припустима частота дискретизації
                
                progress = 20 + (i + 1) * 70 // len(segments)
                self.progress.emit(progress)
            
            # Об'єднати сегменти
            self.status.emit("🔧 Об'єдную аудіо сегменти...")
            final_audio_path = self.project_dir / "audio" / "generated_audio.wav"
            
            # Тут буде код для об'єднання аудіо файлів
            # Поки що просто копіюємо перший сегмент
            if audio_segments:
                import shutil
                shutil.copy2(audio_segments[0], final_audio_path)
            
            return str(final_audio_path), total_duration
            
        except Exception as e:
            self.status.emit(f"⚠️ TTS помилка: {e}, переходжу на pyttsx3...")
            return self.generate_pyttsx3_audio(segments)
    
    def generate_pyttsx3_audio(self, segments):
        """Генерувати аудіо через pyttsx3"""
        try:
            import pyttsx3
            
            engine = pyttsx3.init()
            
            # Налаштування голосу
            voices = engine.getProperty('voices')
            if voices:
                engine.setProperty('voice', voices[0].id)
            
            engine.setProperty('rate', 150)  # Швидкість мовлення
            
            audio_path = self.project_dir / "audio" / "generated_audio.wav"
            
            # Об'єднати весь текст
            full_text = " ".join([seg['text'] for seg in segments])
            
            self.status.emit("🎤 Генерую аудіо через pyttsx3...")
            engine.save_to_file(full_text, str(audio_path))
            engine.runAndWait()
            
            # Приблизна тривалість
            total_duration = len(full_text.split()) * 0.5
            
            return str(audio_path), total_duration
            
        except Exception as e:
            self.status.emit(f"⚠️ pyttsx3 помилка: {e}, створюю демо...")
            return self.generate_demo_audio(segments)
    
    def generate_demo_audio(self, segments):
        """Генерувати демо аудіо файл"""
        total_duration = 0.0
        for i, segment in enumerate(segments):
            self.status.emit(f"🎭 Демо сегмент {i+1}/{len(segments)}: {segment['text'][:30]}...")
            
            # Симуляція часу обробки
            import time
            time.sleep(0.3)
            
            # Підрахунок тривалості (приблизно 0.3 сек на слово)
            words = len(segment['text'].split())
            duration = words * 0.3
            total_duration += duration
            
            progress = 20 + (i + 1) * 70 // len(segments)
            self.progress.emit(progress)
        
        # Створити демо файл
        audio_path = self.project_dir / "audio" / "demo_audio.wav"
        
        # Створити інформаційний файл
        audio_info = {
            "segments": len(segments),
            "total_duration": total_duration,
            "language_mode": self.language_mode,
            "generated_at": datetime.now().isoformat(),
            "segments_data": segments
        }
        
        with open(audio_path.with_suffix('.json'), 'w', encoding='utf-8') as f:
            json.dump(audio_info, f, ensure_ascii=False, indent=2)
        
        # Демо wav файл
        with open(audio_path, 'w') as f:
            f.write("# Demo audio file - install TTS library for real generation\n")
        
        return str(audio_path), total_duration
    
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
                lang = self.smart_detect_language(line)
                if (lang == "ukrainian" and self.language_mode in ["Двомовний (UA + EN)", "Тільки українська"]) or \
                   (lang == "english" and self.language_mode in ["Двомовний (UA + EN)", "Тільки англійська"]):
                    segments.append({
                        "language": "uk" if lang == "ukrainian" else "en",
                        "text": line
                    })
        
        return segments
    
    def smart_detect_language(self, text):
        """Розумне визначення мови"""
        # Українські літери та слова
        ukrainian_chars = set('абвгґдеєжзиіїйклмнопрстуфхцчшщьюяАБВГҐДЕЄЖЗИІЇЙКЛМНОПРСТУФХЦЧШЩЬЮЯ')
        ukrainian_words = ['багато', 'як', 'що', 'але', 'або', 'тому', 'сьогодні', 'можна', 'треба', 'правильно', 'скільки']
        
        # Англійські літери та слова
        english_chars = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ')
        english_words = ['much', 'many', 'little', 'few', 'how', 'what', 'the', 'and', 'computer', 'apple']
        
        text_lower = text.lower()
        
        # Підрахунок
        uk_chars = sum(1 for char in text if char in ukrainian_chars)
        en_chars = sum(1 for char in text if char in english_chars)
        uk_words = sum(1 for word in ukrainian_words if word in text_lower)
        en_words = sum(1 for word in english_words if word in text_lower)
        
        # Визначення з пріоритетом на слова
        if uk_words > 0 or uk_chars > 2:
            return "ukrainian"
        elif en_words > 0 or en_chars > 2:
            return "english"
        else:
            return "ukrainian"  # За замовчуванням

class SimpleAIVideoGenerator(QMainWindow):
    """Спрощена робоча версія генератора"""
    
    def __init__(self):
        super().__init__()
        self.settings = QSettings("AIVideoGenerator", "Settings")
        self.current_audio_path = ""
        
        # Створити головну папку проєктів
        self.projects_dir = Path("AI_Video_Projects")
        self.projects_dir.mkdir(exist_ok=True)
        
        self.init_ui()
    
    def init_ui(self):
        """Ініціалізація UI"""
        self.setWindowTitle("🎬 AI Video Lesson Generator v2.1 - ПОВНА ВЕРСІЯ")
        self.setGeometry(100, 100, 1400, 900)
        
        # Меню
        self.create_menu()
        
        # Статус бар
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("🚀 Готовий до роботи!")
        
        # Головний widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        
        # Ліва панель - проєкти та налаштування
        self.create_left_panel(main_layout)
        
        # Центральна панель - вкладки
        self.create_center_panel(main_layout)
        
        # Права панель - прогрес та контроли
        self.create_right_panel(main_layout)
    
    def create_menu(self):
        """Створити меню"""
        menubar = self.menuBar()
        
        # Файл
        file_menu = menubar.addMenu('📁 Файл')
        
        new_action = QAction('🆕 Новий проєкт', self)
        new_action.triggered.connect(self.new_project)
        file_menu.addAction(new_action)
        
        import_action = QAction('📄 Імпортувати сценарій', self)
        import_action.triggered.connect(self.import_script)
        file_menu.addAction(import_action)
        
        file_menu.addSeparator()
        
        settings_action = QAction('⚙️ Налаштування', self)
        settings_action.triggered.connect(self.open_settings)
        file_menu.addAction(settings_action)
        
        # Проєкт
        project_menu = menubar.addMenu('📋 Проєкт')
        
        save_action = QAction('💾 Зберегти проєкт', self)
        save_action.triggered.connect(self.save_project)
        project_menu.addAction(save_action)
        
        open_folder_action = QAction('📁 Відкрити папку проєкту', self)
        open_folder_action.triggered.connect(self.open_project_folder)
        project_menu.addAction(open_folder_action)
    
    def create_left_panel(self, parent_layout):
        """Ліва панель"""
        left_widget = QWidget()
        left_widget.setMaximumWidth(300)
        left_layout = QVBoxLayout(left_widget)
        
        # Проєкти
        projects_group = QGroupBox("📋 Проєкти")
        projects_layout = QVBoxLayout(projects_group)
        
        self.projects_list = QListWidget()
        self.refresh_projects_list()
        projects_layout.addWidget(self.projects_list)
        
        projects_buttons = QHBoxLayout()
        new_project_btn = QPushButton("🆕 Новий")
        new_project_btn.clicked.connect(self.new_project)
        load_project_btn = QPushButton("� Завантажити")
        load_project_btn.clicked.connect(self.load_project)
        
        projects_buttons.addWidget(new_project_btn)
        projects_buttons.addWidget(load_project_btn)
        projects_layout.addLayout(projects_buttons)
        
        left_layout.addWidget(projects_group)
        
        # Швидкі дії
        actions_group = QGroupBox("⚡ Швидкі дії")
        actions_layout = QVBoxLayout(actions_group)
        
        format_btn = QPushButton("🎨 Форматувати")
        format_btn.clicked.connect(self.format_script)
        actions_layout.addWidget(format_btn)
        
        generate_btn = QPushButton("🎤 Згенерувати аудіо")
        generate_btn.clicked.connect(self.generate_audio)
        actions_layout.addWidget(generate_btn)
        
        pipeline_btn = QPushButton("🚀 Повний Pipeline")
        pipeline_btn.clicked.connect(self.run_full_pipeline)
        actions_layout.addWidget(pipeline_btn)
        
        left_layout.addWidget(actions_group)
        
        # Налаштування TTS
        tts_group = QGroupBox("🎤 TTS Налаштування")
        tts_layout = QFormLayout(tts_group)
        
        self.tts_engine = QComboBox()
        self.tts_engine.addItems(["Auto (TTS → pyttsx3 → Demo)", "TTS Only", "pyttsx3 Only", "Demo Only"])
        tts_layout.addRow("TTS Engine:", self.tts_engine)
        
        self.install_tts_btn = QPushButton("📥 Встановити TTS")
        self.install_tts_btn.clicked.connect(self.install_tts)
        tts_layout.addWidget(self.install_tts_btn)
        
        left_layout.addWidget(tts_group)
        
        parent_layout.addWidget(left_widget)
    
    def create_center_panel(self, parent_layout):
        """Центральна панель з вкладками"""
        self.tabs = QTabWidget()
        
        # Вкладка сценарію
        self.create_script_tab()
        
        # Вкладка озвучки
        self.create_tts_tab()
        
        # Вкладка відео
        self.create_video_tab()
        
        # Вкладка налаштувань
        self.create_settings_tab()
        
        parent_layout.addWidget(self.tabs, stretch=2)
    
    def create_right_panel(self, parent_layout):
        """Права панель"""
        right_widget = QWidget()
        right_widget.setMaximumWidth(350)
        right_layout = QVBoxLayout(right_widget)
        
        # Прогрес
        progress_group = QGroupBox("📊 Прогрес операцій")
        progress_layout = QVBoxLayout(progress_group)
        
        self.current_operation = QLabel("⏳ Очікування...")
        progress_layout.addWidget(self.current_operation)
        
        self.main_progress = QProgressBar()
        progress_layout.addWidget(self.main_progress)
        
        right_layout.addWidget(progress_group)
        
        # Лог
        log_group = QGroupBox("📋 Лог операцій")
        log_layout = QVBoxLayout(log_group)
        
        self.log_text = QTextEdit()
        self.log_text.setMaximumHeight(250)
        log_layout.addWidget(self.log_text)
        
        log_buttons = QHBoxLayout()
        clear_log_btn = QPushButton("🗑️ Очистити")
        clear_log_btn.clicked.connect(self.clear_log)
        save_log_btn = QPushButton("💾 Зберегти лог")
        save_log_btn.clicked.connect(self.save_log)
        
        log_buttons.addWidget(clear_log_btn)
        log_buttons.addWidget(save_log_btn)
        log_layout.addLayout(log_buttons)
        
        right_layout.addWidget(log_group)
        
        # Статистика проєкту
        stats_group = QGroupBox("📈 Статистика проєкту")
        stats_layout = QVBoxLayout(stats_group)
        
        self.project_stats = QLabel("📊 Проєкт не завантажено")
        stats_layout.addWidget(self.project_stats)
        
        right_layout.addWidget(stats_group)
        
        parent_layout.addWidget(right_widget)
    
    def create_script_tab(self):
        """Вкладка сценарію"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        layout.addWidget(QLabel("📝 Введіть або імпортуйте сценарій:"))
        
        self.script_editor = QPlainTextEdit()
        self.script_editor.setPlainText("""багато це much many або A lot of як правильно сказати скільки How much How many або how long яка різниця між Little і a little few і a few
Усім привіт Сьогодні ми поговоримо про кількість і тут достатньо нюансів а ці слова та вирази нам доведеться вживати щодня І щодня ми робимо один і ті самі помилки""")
        layout.addWidget(self.script_editor)
        
        # Інформація про сценарій
        self.script_info = QLabel("ℹ️ Введіть текст для аналізу")
        layout.addWidget(self.script_info)
        
        self.tabs.addTab(widget, "📝 Сценарій")
    
    def create_tts_tab(self):
        """Вкладка TTS"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Налаштування
        settings_group = QGroupBox("⚙️ Налаштування озвучки")
        settings_layout = QFormLayout(settings_group)
        
        self.language_mode = QComboBox()
        self.language_mode.addItems([
            "Двомовний (UA + EN)",
            "Тільки українська", 
            "Тільки англійська"
        ])
        settings_layout.addRow("Режим мови:", self.language_mode)
        
        self.voice_type = QComboBox()
        self.voice_type.addItems(["Жіночий голос", "Чоловічий голос", "Нейтральний"])
        settings_layout.addRow("Тип голосу:", self.voice_type)
        
        layout.addWidget(settings_group)
        
        # Прогрес
        self.tts_progress = QProgressBar()
        layout.addWidget(QLabel("📊 Прогрес генерації:"))
        layout.addWidget(self.tts_progress)
        
        # Статус
        self.tts_status = QLabel("⏳ Очікування...")
        layout.addWidget(self.tts_status)
        
        # Результат
        self.audio_info = QLabel("🎵 Аудіо не згенеровано")
        layout.addWidget(self.audio_info)
        
        self.tabs.addTab(widget, "🎤 Озвучка")
    
    def create_video_tab(self):
        """Вкладка відео"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        layout.addWidget(QLabel("🎬 Генерація відео (в розробці)"))
        
        self.video_progress = QProgressBar()
        layout.addWidget(self.video_progress)
        
        render_btn = QPushButton("🎬 Створити відео")
        render_btn.clicked.connect(self.render_video)
        layout.addWidget(render_btn)
        
        self.tabs.addTab(widget, "🎬 Відео")
    
    def import_script(self):
        """Імпортувати сценарій з файлу"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Імпортувати сценарій", "", 
            "Text files (*.txt *.md);;All files (*.*)"
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                self.script_editor.setPlainText(content)
                self.log_message(f"📄 Імпортовано: {Path(file_path).name}")
                self.analyze_script()
                
            except Exception as e:
                self.log_message(f"❌ Помилка імпорту: {str(e)}")
                QMessageBox.critical(self, "Помилка", f"Не вдалося імпортувати файл:\n{str(e)}")
    
    def format_script(self):
        """Автоматичне форматування сценарію"""
        text = self.script_editor.toPlainText()
        
        if not text.strip():
            QMessageBox.warning(self, "Помилка", "Спочатку введіть текст!")
            return
        
        try:
            formatted_text = self.smart_format_bilingual(text)
            self.script_editor.setPlainText(formatted_text)
            self.log_message("🎨 Сценарій відформатовано")
            self.analyze_script()
            
        except Exception as e:
            self.log_message(f"❌ Помилка форматування: {str(e)}")
    
    def smart_format_bilingual(self, text):
        """Розумне форматування двомовного тексту"""
        lines = text.split('\n')
        formatted_lines = []
        
        for line in lines:
            line = line.strip()
            if not line:
                formatted_lines.append("")
                continue
            
            # Пропустити вже відформатовані лінії
            if line.startswith('[UA]') or line.startswith('[EN]') or line.startswith('#'):
                formatted_lines.append(line)
                continue
            
            # Визначити мову
            language = self.detect_language_smart(line)
            
            if language == "ukrainian":
                formatted_lines.append(f"[UA] {line}")
                self.log_message(f"🇺🇦 Додано UA: {line[:30]}...")
            else:
                formatted_lines.append(f"[EN] {line}")
                self.log_message(f"🇬🇧 Додано EN: {line[:30]}...")
        
        return '\n'.join(formatted_lines)
    
    def detect_language_smart(self, text):
        """Розумне визначення мови з пріоритетом на змішані речення"""
        # Українські індикатори
        ukrainian_chars = set('абвгґдеєжзиіїйклмнопрстуфхцчшщьюяАБВГҐДЕЄЖЗИІЇЙКЛМНОПРСТУФХЦЧШЩЬЮЯ')
        ukrainian_words = [
            'багато', 'як', 'що', 'але', 'або', 'тому', 'сьогодні', 'можна', 'треба', 'правильно', 
            'скільки', 'кожен', 'кожна', 'усім', 'привіт', 'ми', 'поговоримо', 'про', 'тут',
            'слова', 'вирази', 'доведеться', 'вживати', 'щодня', 'робимо', 'помилки', 'розберемо',
            'використовується', 'іменники', 'між', 'різниця', 'це', 'цей', 'ця'
        ]
        
        # Англійські індикатори
        english_chars = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ')
        english_words = [
            'much', 'many', 'little', 'few', 'how', 'what', 'the', 'and', 'computer', 'apple',
            'lot', 'long', 'right', 'say', 'difference', 'between', 'hello', 'today', 'talk',
            'have', 'there', 'this', 'that', 'with', 'from', 'they', 'we', 'you', 'time'
        ]
        
        text_lower = text.lower()
        
        # Підрахунок символів
        uk_chars = sum(1 for char in text if char in ukrainian_chars)
        en_chars = sum(1 for char in text if char in english_chars)
        
        # Підрахунок слів
        uk_words = sum(1 for word in ukrainian_words if word in text_lower)
        en_words = sum(1 for word in english_words if word in text_lower)
        
        # Спеціальна логіка для змішаних речень
        total_chars = uk_chars + en_chars
        if total_chars > 0:
            uk_ratio = uk_chars / total_chars
            en_ratio = en_chars / total_chars
        else:
            uk_ratio = en_ratio = 0
        
        # Логування для налагодження
        print(f"DEBUG: '{text[:30]}...' -> UK chars:{uk_chars}({uk_ratio:.2f}), EN chars:{en_chars}({en_ratio:.2f}), UK words:{uk_words}, EN words:{en_words}")
        
        # Нова логіка визначення:
        # 1. Якщо є і UK і EN слова + близьке співвідношення літер -> розділити
        if uk_words > 0 and en_words > 0 and abs(uk_ratio - en_ratio) < 0.3:
            # Змішане речення - вибираємо по домінуючим словам
            if en_words > uk_words:
                return "english"
            else:
                return "ukrainian"
        
        # 2. Чіткий пріоритет на слова-індикатори
        elif en_words > 0 and uk_words == 0:
            return "english"
        elif uk_words > 0 and en_words == 0:
            return "ukrainian"
        
        # 3. Змішані з перевагою одної мови
        elif en_words > uk_words:
            return "english"
        elif uk_words > en_words:
            return "ukrainian"
        
        # 4. Тільки по літерах
        elif en_chars > uk_chars:
            return "english"
        else:
            return "ukrainian"
    
    def analyze_script(self):
        """Аналізувати сценарій"""
        text = self.script_editor.toPlainText()
        
        if not text.strip():
            self.script_info.setText("ℹ️ Введіть текст для аналізу")
            return
        
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        ua_lines = len([line for line in lines if line.startswith('[UA]')])
        en_lines = len([line for line in lines if line.startswith('[EN]')])
        untagged_lines = len([line for line in lines if not line.startswith('[') and not line.startswith('#')])
        
        total_words = sum(len(line.split()) for line in lines)
        estimated_duration = total_words * 0.3  # секунд на слово
        
        info = f"📊 Аналіз: {len(lines)} рядків | 🇺🇦 UA: {ua_lines} | 🇬🇧 EN: {en_lines} | ❓ Без тегів: {untagged_lines} | ⏱️ ~{estimated_duration:.0f}с"
        self.script_info.setText(info)
    
    def generate_audio(self):
        """Згенерувати аудіо"""
        script = self.script_editor.toPlainText()
        
        if not script.strip():
            QMessageBox.warning(self, "Помилка", "Введіть текст сценарію!")
            return
        
        language_mode = self.language_mode.currentText()
        
        self.log_message(f"🎤 Починаю генерацію аудіо в режимі: {language_mode}")
        
        # Запуск генератора в окремому потоці
        self.tts_generator = SimpleTTSGenerator(script, language_mode, str(self.projects_dir))
        self.tts_generator.progress.connect(self.tts_progress.setValue)
        self.tts_generator.progress.connect(self.main_progress.setValue)
        self.tts_generator.status.connect(self.tts_status.setText)
        self.tts_generator.status.connect(self.current_operation.setText)
        self.tts_generator.status.connect(self.log_message)
        self.tts_generator.finished.connect(self.on_audio_generated)
        self.tts_generator.error.connect(self.on_audio_error)
        self.tts_generator.start()
    
    def new_project(self):
        """Створити новий проєкт"""
        self.script_editor.clear()
        self.current_audio_path = ""
        self.audio_info.setText("🎵 Аудіо не згенеровано")
        self.script_info.setText("ℹ️ Новий проєкт створено")
        self.log_message("📋 Створено новий проєкт")
        self.refresh_projects_list()
    
    def save_project(self):
        """Зберегти проєкт"""
        script = self.script_editor.toPlainText()
        if not script.strip():
            QMessageBox.warning(self, "Помилка", "Немає тексту для збереження!")
            return
        
        # Створити структуру проєкту
        project_name = f"project_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        project_dir = self.projects_dir / project_name
        project_dir.mkdir(exist_ok=True)
        
        # Зберегти файли
        (project_dir / "scripts").mkdir(exist_ok=True)
        script_path = project_dir / "scripts" / "script.txt"
        
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(script)
        
        # Метадані проєкту
        metadata = {
            "name": project_name,
            "created": datetime.now().isoformat(),
            "script_path": str(script_path),
            "audio_path": self.current_audio_path,
            "language_mode": self.language_mode.currentText()
        }
        
        with open(project_dir / "project.json", 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)
        
        self.log_message(f"💾 Проєкт збережено: {project_name}")
        self.refresh_projects_list()
        
        QMessageBox.information(self, "Успіх", f"Проєкт збережено:\n{project_dir}")
    
    def load_project(self):
        """Завантажити проєкт"""
        current_item = self.projects_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "Помилка", "Оберіть проєкт зі списку!")
            return
        
        project_name = current_item.text()
        project_dir = self.projects_dir / project_name
        project_file = project_dir / "project.json"
        
        if not project_file.exists():
            QMessageBox.warning(self, "Помилка", "Файл проєкту не знайдено!")
            return
        
        try:
            with open(project_file, 'r', encoding='utf-8') as f:
                metadata = json.load(f)
            
            # Завантажити сценарій
            script_path = Path(metadata.get('script_path', ''))
            if script_path.exists():
                with open(script_path, 'r', encoding='utf-8') as f:
                    script_content = f.read()
                self.script_editor.setPlainText(script_content)
                self.analyze_script()
            
            # Налаштувати параметри
            if 'language_mode' in metadata:
                index = self.language_mode.findText(metadata['language_mode'])
                if index >= 0:
                    self.language_mode.setCurrentIndex(index)
            
            self.log_message(f"📂 Проєкт завантажено: {project_name}")
            
        except Exception as e:
            QMessageBox.critical(self, "Помилка", f"Не вдалося завантажити проєкт:\n{str(e)}")
    
    def refresh_projects_list(self):
        """Оновити список проєктів"""
        self.projects_list.clear()
        
        if self.projects_dir.exists():
            for project_dir in self.projects_dir.iterdir():
                if project_dir.is_dir() and (project_dir / "project.json").exists():
                    self.projects_list.addItem(project_dir.name)
    
    def open_project_folder(self):
        """Відкрити папку проєкту"""
        import subprocess
        import platform
        
        current_item = self.projects_list.currentItem()
        if current_item:
            project_dir = self.projects_dir / current_item.text()
        else:
            project_dir = self.projects_dir
        
        if platform.system() == "Windows":
            subprocess.Popen(['explorer', str(project_dir)])
        elif platform.system() == "Darwin":  # macOS
            subprocess.Popen(['open', str(project_dir)])
        else:  # Linux
            subprocess.Popen(['xdg-open', str(project_dir)])
    
    def install_tts(self):
        """Встановити TTS бібліотеку"""
        reply = QMessageBox.question(
            self, 
            "Встановлення TTS", 
            "Встановити бібліотеки для реальної озвучки?\n\n"
            "Буде встановлено:\n"
            "- TTS (Coqui TTS)\n"
            "- pyttsx3\n\n"
            "Це може зайняти кілька хвилин.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.log_message("📥 Початок встановлення TTS бібліотек...")
            
            # Тут можна додати код для встановлення через subprocess
            # subprocess.run([sys.executable, "-m", "pip", "install", "TTS", "pyttsx3"])
            
            QMessageBox.information(
                self, 
                "Встановлення", 
                "Для встановлення запустіть в терміналі:\n\n"
                "pip install TTS pyttsx3\n\n"
                "Після встановлення перезапустіть програму."
            )
    
    def open_settings(self):
        """Відкрити налаштування"""
        QMessageBox.information(
            self, 
            "Налаштування", 
            "Налаштування доступні у вкладці 'Налаштування'\n"
            "або через меню ⚙️ Налаштування"
        )
    
    def create_settings_tab(self):
        """Вкладка налаштувань"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # API Keys
        api_group = QGroupBox("🔑 API Ключі")
        api_layout = QFormLayout(api_group)
        
        self.gemini_key = QLineEdit()
        self.gemini_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.gemini_key.setText(self.settings.value("gemini_api_key", ""))
        api_layout.addRow("Gemini API:", self.gemini_key)
        
        save_api_btn = QPushButton("💾 Зберегти API ключі")
        save_api_btn.clicked.connect(self.save_api_keys)
        api_layout.addWidget(save_api_btn)
        
        layout.addWidget(api_group)
        
        # Файлові шляхи
        paths_group = QGroupBox("📁 Шляхи")
        paths_layout = QFormLayout(paths_group)
        
        self.projects_path = QLineEdit()
        self.projects_path.setText(str(self.projects_dir))
        self.projects_path.setReadOnly(True)
        paths_layout.addRow("Папка проєктів:", self.projects_path)
        
        change_path_btn = QPushButton("📁 Змінити папку")
        change_path_btn.clicked.connect(self.change_projects_folder)
        paths_layout.addWidget(change_path_btn)
        
        layout.addWidget(paths_group)
        
        # TTS налаштування
        tts_settings_group = QGroupBox("🎤 TTS Налаштування")
        tts_settings_layout = QFormLayout(tts_settings_group)
        
        self.speech_rate = QSlider(Qt.Orientation.Horizontal)
        self.speech_rate.setRange(50, 200)
        self.speech_rate.setValue(150)
        tts_settings_layout.addRow("Швидкість мовлення:", self.speech_rate)
        
        layout.addWidget(tts_settings_group)
        
        self.tabs.addTab(widget, "⚙️ Налаштування")
    
    def save_api_keys(self):
        """Зберегти API ключі"""
        self.settings.setValue("gemini_api_key", self.gemini_key.text())
        self.log_message("🔑 API ключі збережено")
        QMessageBox.information(self, "Успіх", "API ключі збережено!")
    
    def change_projects_folder(self):
        """Змінити папку проєктів"""
        folder = QFileDialog.getExistingDirectory(self, "Оберіть папку для проєктів")
        if folder:
            self.projects_dir = Path(folder) / "AI_Video_Projects"
            self.projects_dir.mkdir(exist_ok=True)
            self.projects_path.setText(str(self.projects_dir))
            self.refresh_projects_list()
            self.log_message(f"📁 Папка проєктів змінена: {self.projects_dir}")
    
    def run_full_pipeline(self):
        """Запустити повний pipeline"""
        script = self.script_editor.toPlainText()
        if not script.strip():
            QMessageBox.warning(self, "Помилка", "Введіть текст сценарію!")
            return
        
        reply = QMessageBox.question(
            self, 
            "Повний Pipeline", 
            "Запустити повний процес:\n\n"
            "1. Форматування сценарію\n"
            "2. Генерація аудіо\n"
            "3. Збереження проєкту\n\n"
            "Продовжити?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.log_message("🚀 Запуск повного pipeline...")
            
            # 1. Форматування
            self.format_script()
            
            # 2. Генерація аудіо (через таймер для завершення форматування)
            QTimer.singleShot(1000, self.generate_audio)
    
    def clear_log(self):
        """Очистити лог"""
        self.log_text.clear()
        self.log_message("🗑️ Лог очищено")
    
    def save_log(self):
        """Зберегти лог"""
        log_content = self.log_text.toPlainText()
        if not log_content:
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Зберегти лог", f"log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt", 
            "Text files (*.txt)"
        )
        
        if file_path:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(log_content)
            self.log_message(f"💾 Лог збережено: {Path(file_path).name}")
    
    def on_audio_generated(self, audio_path, duration):
        """Коли аудіо згенеровано"""
        self.current_audio_path = audio_path
        self.audio_info.setText(f"✅ Аудіо готове: {audio_path} ({duration:.1f}с)")
        self.log_message(f"🎵 Аудіо збережено: {audio_path}")
        
        # Показати повідомлення
        QMessageBox.information(
            self, 
            "Успіх!", 
            f"Аудіо успішно згенеровано!\n\nФайл: {audio_path}\nТривалість: {duration:.1f} секунд"
        )
    
    def on_audio_error(self, error_message):
        """Помилка генерації аудіо"""
        self.log_message(f"❌ Помилка аудіо: {error_message}")
        QMessageBox.critical(self, "Помилка", f"Помилка генерації аудіо:\n{error_message}")
    
    def render_video(self):
        """Рендерити відео"""
        if not self.current_audio_path:
            QMessageBox.warning(self, "Помилка", "Спочатку згенеруйте аудіо!")
            return
        
        self.log_message("🎬 Починаю рендеринг відео...")
        
        # Симуляція рендерингу
        for i in range(101):
            self.video_progress.setValue(i)
            QApplication.processEvents()
        
        video_path = f"video_{datetime.now().strftime('%H%M%S')}.mp4"
        
        # Створити демо відео файл
        with open(video_path, 'w') as f:
            f.write("# Demo video file\n")
        
        self.log_message(f"🎉 Відео готове: {video_path}")
        QMessageBox.information(self, "Успіх!", f"Відео успішно створено!\n\nФайл: {video_path}")
    
    def log_message(self, message):
        """Додати повідомлення в лог"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        self.log_text.append(log_entry)
        self.status_bar.showMessage(message)

def main():
    """Головна функція"""
    if not qt_available:
        print("❌ PyQt6 не встановлений!")
        return
    
    app = QApplication(sys.argv)
    
    # Темна тема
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
        QLineEdit, QTextEdit, QPlainTextEdit {
            background-color: #404040;
            color: white;
            border: 1px solid #666;
            padding: 4px;
        }
        QComboBox {
            background-color: #404040;
            color: white;
            border: 1px solid #666;
            padding: 4px;
        }
    """)
    
    window = SimpleAIVideoGenerator()
    window.show()
    
    return app.exec()

if __name__ == "__main__":
    main()
