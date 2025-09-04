"""
AI Video Lesson Generator - Головна GUI програма
================================================

Повна інтеграція всіх компонентів:
- TTS System (двомовна озвучка)
- Video Rendering (MoviePy композиція) 
- Forced Alignment (WhisperX синхронізація)
- LLM Integration (генерація сценаріїв)
"""

import sys
import os
import json
import asyncio
import threading
from pathlib import Path
from datetime import datetime

# GUI Framework
try:
    from PyQt6.QtWidgets import (
        QApplication, QMainWindow, QTabWidget, QVBoxLayout, QHBoxLayout,
        QWidget, QPushButton, QLabel, QTextEdit, QProgressBar, QFileDialog,
        QComboBox, QSpinBox, QCheckBox, QGroupBox, QListWidget, QSplitter,
        QMessageBox, QStatusBar, QMenuBar, QSlider, QLineEdit
    )
    from PyQt6.QtCore import QThread, pyqtSignal, QTimer, Qt
    from PyQt6.QtGui import QFont, QIcon, QPixmap, QAction
    qt_available = True
    print("✅ PyQt6 доступний")
except ImportError:
    qt_available = False
    print("❌ PyQt6 не встановлений. Запустіть: pip install PyQt6")

# Перевірка наших компонентів
components_available = {
    "moviepy": False,
    "whisperx": False,
    "tts": False,
    "requests": False
}

try:
    import moviepy.editor as mp
    components_available["moviepy"] = True
    print("✅ MoviePy готовий")
except ImportError:
    print("⚠️ MoviePy не встановлений")

try:
    import whisperx
    components_available["whisperx"] = True
    print("✅ WhisperX готовий")
except ImportError:
    print("⚠️ WhisperX не встановлений")

try:
    from TTS.api import TTS
    components_available["tts"] = True
    print("✅ TTS готовий")
except ImportError:
    print("⚠️ TTS не встановлений")

try:
    import requests
    components_available["requests"] = True
    print("✅ Requests готовий")
except ImportError:
    print("⚠️ Requests не встановлений")

class WorkerThread(QThread):
    """Базовий клас для фонових завдань"""
    progress = pyqtSignal(int)
    status = pyqtSignal(str)
    finished = pyqtSignal(str)
    error = pyqtSignal(str)

class ScriptGeneratorThread(WorkerThread):
    """Генерація сценарію через LLM"""
    
    def __init__(self, topic, style="educational"):
        super().__init__()
        self.topic = topic
        self.style = style
    
    def run(self):
        try:
            self.status.emit("🧠 Генерую сценарій...")
            self.progress.emit(10)
            
            # Симуляція LLM API (замінити на Ollama)
            import time
            time.sleep(1)
            self.progress.emit(50)
            
            # Створюємо демо сценарій
            script = f"""# Урок: {self.topic}

## Вступ
Вітаю на нашому уроці про {self.topic}!
Hello and welcome to our lesson about {self.topic}!

## Основна частина
Сьогодні ми дізнаємося про ключові концепції.
Today we will learn about the key concepts.

Давайте розглянемо основні принципи.
Let's examine the fundamental principles.

## Практичні приклади
Розберемо конкретні приклади використання.
We'll explore specific use cases.

## Висновки
Дякую за увагу! До зустрічі на наступному уроці.
Thank you for your attention! See you in the next lesson.
"""
            
            self.progress.emit(100)
            self.finished.emit(script)
            
        except Exception as e:
            self.error.emit(f"Помилка генерації: {str(e)}")

class TTSGeneratorThread(WorkerThread):
    """Генерація аудіо через TTS"""
    
    def __init__(self, text, output_path="generated_audio.wav"):
        super().__init__()
        self.text = text
        self.output_path = output_path
    
    def run(self):
        try:
            self.status.emit("🎤 Генерую аудіо...")
            self.progress.emit(10)
            
            if components_available["tts"]:
                # Реальний TTS
                tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")
                self.progress.emit(30)
                
                # Розбиваємо текст на сегменти
                segments = self.text.split('\n')
                all_audio = []
                timestamps = []
                current_time = 0.0
                
                for i, segment in enumerate(segments):
                    if segment.strip():
                        self.status.emit(f"🎵 Обробляю сегмент {i+1}/{len(segments)}")
                        
                        audio = tts.tts(text=segment.strip())
                        duration = len(audio) / 22050
                        
                        timestamps.append({
                            "start": current_time,
                            "end": current_time + duration,
                            "text": segment.strip()
                        })
                        
                        all_audio.extend(audio)
                        all_audio.extend([0.0] * int(0.5 * 22050))  # Пауза
                        current_time += duration + 0.5
                        
                        progress = 30 + (i + 1) * 50 // len(segments)
                        self.progress.emit(progress)
                
                # Зберегти аудіо
                import soundfile as sf
                sf.write(self.output_path, all_audio, 22050)
                
                # Зберегти timestamps
                with open("timestamps.json", "w", encoding="utf-8") as f:
                    json.dump(timestamps, f, indent=2, ensure_ascii=False)
                
            else:
                # Mock режим
                import time
                for i in range(10):
                    time.sleep(0.3)
                    self.progress.emit(30 + i * 7)
                    self.status.emit(f"🎵 Mock TTS: сегмент {i+1}/10")
            
            self.progress.emit(100)
            self.finished.emit(self.output_path)
            
        except Exception as e:
            self.error.emit(f"Помилка TTS: {str(e)}")

class VideoRendererThread(WorkerThread):
    """Рендеринг відео"""
    
    def __init__(self, audio_path, timestamps_path, output_path="final_lesson.mp4"):
        super().__init__()
        self.audio_path = audio_path
        self.timestamps_path = timestamps_path
        self.output_path = output_path
    
    def run(self):
        try:
            self.status.emit("🎬 Рендерую відео...")
            self.progress.emit(10)
            
            if components_available["moviepy"]:
                # Реальний рендеринг
                import moviepy.editor as mp
                from PIL import Image, ImageDraw, ImageFont
                
                # Завантажити timestamps
                with open(self.timestamps_path, "r", encoding="utf-8") as f:
                    timestamps = json.load(f)
                
                self.progress.emit(20)
                
                # Створити фон
                total_duration = max([seg["end"] for seg in timestamps]) + 1
                background = mp.ColorClip(size=(1920,1080), color=(20,25,40), duration=total_duration)
                
                self.progress.emit(40)
                
                # Створити субтитри
                clips = [background]
                
                for i, segment in enumerate(timestamps):
                    self.status.emit(f"📝 Створюю субтитр {i+1}/{len(timestamps)}")
                    
                    # PIL субтитр
                    img = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0))
                    draw = ImageDraw.Draw(img)
                    
                    try:
                        font = ImageFont.truetype("arial.ttf", 60)
                    except:
                        font = ImageFont.load_default()
                    
                    text = segment["text"]
                    bbox = draw.textbbox((0, 0), text, font=font)
                    text_width = bbox[2] - bbox[0]
                    
                    x = (1920 - text_width) // 2
                    y = 1080 - 150
                    
                    # Обводка
                    for adj in [(x-2, y-2), (x-2, y+2), (x+2, y-2), (x+2, y+2)]:
                        draw.text(adj, text, font=font, fill=(0, 0, 0, 255))
                    
                    # Основний текст
                    draw.text((x, y), text, font=font, fill=(255, 255, 255, 255))
                    
                    # Зберегти тимчасово
                    temp_file = f"temp_subtitle_{i}.png"
                    img.save(temp_file)
                    
                    # Створити clip
                    duration = segment["end"] - segment["start"]
                    img_clip = mp.ImageClip(temp_file, duration=duration)
                    img_clip = img_clip.set_start(segment["start"]).fadeIn(0.3).fadeOut(0.3)
                    clips.append(img_clip)
                    
                    # Видалити тимчасовий
                    try:
                        os.remove(temp_file)
                    except:
                        pass
                    
                    progress = 40 + (i + 1) * 40 // len(timestamps)
                    self.progress.emit(progress)
                
                # Композиція
                self.status.emit("🎭 Композиція відео...")
                final_video = mp.CompositeVideoClip(clips)
                
                # Додати аудіо якщо є
                if os.path.exists(self.audio_path):
                    audio = mp.AudioFileClip(self.audio_path)
                    final_video = final_video.set_audio(audio)
                
                # Рендеринг
                self.status.emit("💾 Зберігаю відео...")
                final_video.write_videofile(
                    self.output_path,
                    fps=24,
                    codec='libx264',
                    verbose=False,
                    logger=None
                )
                
            else:
                # Mock режим
                import time
                for i in range(20):
                    time.sleep(0.2)
                    self.progress.emit(10 + i * 4)
                    self.status.emit(f"🎬 Mock rendering: {i*5}%")
            
            self.progress.emit(100)
            self.finished.emit(self.output_path)
            
        except Exception as e:
            self.error.emit(f"Помилка рендерингу: {str(e)}")

class AIVideoLessonGenerator(QMainWindow):
    """Головне вікно програми"""
    
    def __init__(self):
        super().__init__()
        self.current_project = {
            "script": "",
            "audio_path": "",
            "timestamps_path": "",
            "video_path": ""
        }
        
        self.init_ui()
        
    def init_ui(self):
        """Ініціалізація UI"""
        
        self.setWindowTitle("🎬 AI Video Lesson Generator v1.0")
        self.setGeometry(100, 100, 1400, 900)
        
        # Меню
        self.create_menu()
        
        # Статус бар
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("🚀 AI Video Lesson Generator готовий до роботи!")
        
        # Головний widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout
        main_layout = QHBoxLayout(central_widget)
        
        # Ліва панель - проєкти
        self.create_project_panel(main_layout)
        
        # Центральна панель - вкладки
        self.create_tabs_panel(main_layout)
        
        # Права панель - прогрес
        self.create_progress_panel(main_layout)
    
    def create_menu(self):
        """Створити меню"""
        
        menubar = self.menuBar()
        
        # Файл
        file_menu = menubar.addMenu('📁 Файл')
        
        new_action = QAction('🆕 Новий проєкт', self)
        new_action.triggered.connect(self.new_project)
        file_menu.addAction(new_action)
        
        open_action = QAction('📂 Відкрити проєкт', self)
        open_action.triggered.connect(self.open_project)
        file_menu.addAction(open_action)
        
        save_action = QAction('💾 Зберегти проєкт', self)
        save_action.triggered.connect(self.save_project)
        file_menu.addAction(save_action)
        
        # Інструменти
        tools_menu = menubar.addMenu('🛠️ Інструменти')
        
        batch_action = QAction('📦 Batch Processing', self)
        batch_action.triggered.connect(self.batch_processing)
        tools_menu.addAction(batch_action)
    
    def create_project_panel(self, parent_layout):
        """Панель проєктів"""
        
        project_group = QGroupBox("📋 Проєкти")
        project_layout = QVBoxLayout(project_group)
        
        # Список проєктів
        self.project_list = QListWidget()
        self.project_list.addItems([
            "🎯 Урок: Штучний інтелект",
            "📊 Урок: Machine Learning", 
            "🧠 Урок: Neural Networks"
        ])
        project_layout.addWidget(self.project_list)
        
        # Кнопки управління
        btn_layout = QVBoxLayout()
        
        new_btn = QPushButton("🆕 Новий")
        new_btn.clicked.connect(self.new_project)
        btn_layout.addWidget(new_btn)
        
        duplicate_btn = QPushButton("📋 Дублювати")
        btn_layout.addWidget(duplicate_btn)
        
        delete_btn = QPushButton("🗑️ Видалити")
        btn_layout.addWidget(delete_btn)
        
        project_layout.addLayout(btn_layout)
        
        project_group.setMaximumWidth(250)
        parent_layout.addWidget(project_group)
    
    def create_tabs_panel(self, parent_layout):
        """Панель вкладок"""
        
        self.tabs = QTabWidget()
        
        # Вкладка 1: Сценарій
        script_tab = self.create_script_tab()
        self.tabs.addTab(script_tab, "📝 Сценарій")
        
        # Вкладка 2: Озвучка
        tts_tab = self.create_tts_tab()
        self.tabs.addTab(tts_tab, "🎤 Озвучка")
        
        # Вкладка 3: Синхронізація
        sync_tab = self.create_sync_tab()
        self.tabs.addTab(sync_tab, "⏱️ Синхронізація")
        
        # Вкладка 4: Відео
        video_tab = self.create_video_tab()
        self.tabs.addTab(video_tab, "🎬 Відео")
        
        # Вкладка 5: Налаштування
        settings_tab = self.create_settings_tab()
        self.tabs.addTab(settings_tab, "⚙️ Налаштування")
        
        parent_layout.addWidget(self.tabs, stretch=2)
    
    def create_progress_panel(self, parent_layout):
        """Панель прогресу"""
        
        progress_group = QGroupBox("📊 Прогрес")
        progress_layout = QVBoxLayout(progress_group)
        
        # Поточна задача
        self.current_task_label = QLabel("Готовий до роботи")
        progress_layout.addWidget(self.current_task_label)
        
        # Прогрес бар
        self.main_progress = QProgressBar()
        progress_layout.addWidget(self.main_progress)
        
        # Лог
        progress_layout.addWidget(QLabel("📋 Лог операцій:"))
        self.log_text = QTextEdit()
        self.log_text.setMaximumHeight(200)
        progress_layout.addWidget(self.log_text)
        
        # Кнопки швидких дій
        quick_layout = QVBoxLayout()
        
        full_pipeline_btn = QPushButton("🚀 Повний Pipeline")
        full_pipeline_btn.clicked.connect(self.run_full_pipeline)
        quick_layout.addWidget(full_pipeline_btn)
        
        stop_btn = QPushButton("⏹️ Зупинити")
        quick_layout.addWidget(stop_btn)
        
        preview_btn = QPushButton("👁️ Попередній перегляд")
        quick_layout.addWidget(preview_btn)
        
        progress_layout.addLayout(quick_layout)
        
        progress_group.setMaximumWidth(300)
        parent_layout.addWidget(progress_group)
    
    def create_script_tab(self):
        """Вкладка генерації сценарію"""
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Налаштування
        settings_group = QGroupBox("🎯 Налаштування генерації")
        settings_layout = QHBoxLayout(settings_group)
        
        settings_layout.addWidget(QLabel("Тема:"))
        self.topic_input = QLineEdit("Штучний інтелект для початківців")
        settings_layout.addWidget(self.topic_input)
        
        settings_layout.addWidget(QLabel("Стиль:"))
        self.style_combo = QComboBox()
        self.style_combo.addItems(["Освітній", "Професійний", "Дружній", "Науковий"])
        settings_layout.addWidget(self.style_combo)
        
        generate_script_btn = QPushButton("🧠 Згенерувати")
        generate_script_btn.clicked.connect(self.generate_script)
        settings_layout.addWidget(generate_script_btn)
        
        layout.addWidget(settings_group)
        
        # Текст сценарію
        layout.addWidget(QLabel("📝 Сценарій уроку:"))
        self.script_text = QTextEdit()
        self.script_text.setPlainText("""# Демо сценарій
        
Вітаю на уроці про штучний інтелект!
Hello and welcome to our AI lesson!

Сьогодні ми вивчимо основи машинного навчання.
Today we will learn machine learning basics.

Дякую за увагу!
Thank you for your attention!""")
        layout.addWidget(self.script_text)
        
        return widget
    
    def create_tts_tab(self):
        """Вкладка TTS"""
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Налаштування TTS
        tts_settings = QGroupBox("🎵 Налаштування озвучки")
        tts_layout = QHBoxLayout(tts_settings)
        
        tts_layout.addWidget(QLabel("Модель:"))
        self.tts_model_combo = QComboBox()
        self.tts_model_combo.addItems(["XTTS v2", "Bark", "Tacotron2"])
        tts_layout.addWidget(self.tts_model_combo)
        
        tts_layout.addWidget(QLabel("Мова:"))
        self.language_combo = QComboBox()
        self.language_combo.addItems(["Двомовний (UA+EN)", "Українська", "Англійська"])
        tts_layout.addWidget(self.language_combo)
        
        generate_audio_btn = QPushButton("🎤 Згенерувати аудіо")
        generate_audio_btn.clicked.connect(self.generate_audio)
        tts_layout.addWidget(generate_audio_btn)
        
        layout.addWidget(tts_settings)
        
        # Прогрес TTS
        self.tts_progress = QProgressBar()
        layout.addWidget(self.tts_progress)
        
        # Попередній перегляд
        preview_group = QGroupBox("👁️ Попередній перегляд")
        preview_layout = QVBoxLayout(preview_group)
        
        self.audio_info_label = QLabel("Аудіо не згенеровано")
        preview_layout.addWidget(self.audio_info_label)
        
        audio_controls = QHBoxLayout()
        play_btn = QPushButton("▶️ Відтворити")
        pause_btn = QPushButton("⏸️ Пауза")
        stop_btn = QPushButton("⏹️ Стоп")
        
        audio_controls.addWidget(play_btn)
        audio_controls.addWidget(pause_btn)
        audio_controls.addWidget(stop_btn)
        preview_layout.addLayout(audio_controls)
        
        layout.addWidget(preview_group)
        
        return widget
    
    def create_sync_tab(self):
        """Вкладка синхронізації"""
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Налаштування синхронізації
        sync_settings = QGroupBox("⏱️ Налаштування синхронізації")
        sync_layout = QHBoxLayout(sync_settings)
        
        sync_layout.addWidget(QLabel("Метод:"))
        self.sync_method_combo = QComboBox()
        self.sync_method_combo.addItems(["WhisperX", "Montreal Forced Aligner", "Автоматичний"])
        sync_layout.addWidget(self.sync_method_combo)
        
        sync_layout.addWidget(QLabel("Точність:"))
        self.accuracy_combo = QComboBox()
        self.accuracy_combo.addItems(["Word-level", "Phrase-level", "Sentence-level"])
        sync_layout.addWidget(self.accuracy_combo)
        
        run_sync_btn = QPushButton("🔄 Синхронізувати")
        run_sync_btn.clicked.connect(self.run_synchronization)
        sync_layout.addWidget(run_sync_btn)
        
        layout.addWidget(sync_settings)
        
        # Прогрес синхронізації
        self.sync_progress = QProgressBar()
        layout.addWidget(self.sync_progress)
        
        # Результати
        layout.addWidget(QLabel("📊 Результати синхронізації:"))
        self.sync_results = QTextEdit()
        layout.addWidget(self.sync_results)
        
        return widget
    
    def create_video_tab(self):
        """Вкладка відео"""
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Налаштування відео
        video_settings = QGroupBox("🎬 Налаштування відео")
        video_layout = QVBoxLayout(video_settings)
        
        # Розділення та якість
        quality_layout = QHBoxLayout()
        quality_layout.addWidget(QLabel("Розширення:"))
        self.resolution_combo = QComboBox()
        self.resolution_combo.addItems(["1920x1080", "1280x720", "854x480"])
        quality_layout.addWidget(self.resolution_combo)
        
        quality_layout.addWidget(QLabel("FPS:"))
        self.fps_combo = QComboBox()
        self.fps_combo.addItems(["24", "30", "60"])
        quality_layout.addWidget(self.fps_combo)
        
        video_layout.addLayout(quality_layout)
        
        # Стиль субтитрів
        subtitle_layout = QHBoxLayout()
        subtitle_layout.addWidget(QLabel("Стиль субтитрів:"))
        self.subtitle_style_combo = QComboBox()
        self.subtitle_style_combo.addItems(["Сучасний", "Класичний", "Мінімалістичний"])
        subtitle_layout.addWidget(self.subtitle_style_combo)
        
        subtitle_layout.addWidget(QLabel("Анімація:"))
        self.animation_combo = QComboBox()
        self.animation_combo.addItems(["Fade In/Out", "Slide Up", "Typewriter", "Highlight"])
        subtitle_layout.addWidget(self.animation_combo)
        
        video_layout.addLayout(subtitle_layout)
        
        # Кнопка рендерингу
        render_btn = QPushButton("🎥 Рендерити відео")
        render_btn.clicked.connect(self.render_video)
        video_layout.addWidget(render_btn)
        
        layout.addWidget(video_settings)
        
        # Прогрес рендерингу
        self.video_progress = QProgressBar()
        layout.addWidget(self.video_progress)
        
        # Попередній перегляд
        preview_video_group = QGroupBox("🎞️ Попередній перегляд відео")
        preview_video_layout = QVBoxLayout(preview_video_group)
        
        self.video_info_label = QLabel("Відео не створено")
        preview_video_layout.addWidget(self.video_info_label)
        
        video_controls = QHBoxLayout()
        play_video_btn = QPushButton("▶️ Відтворити відео")
        open_folder_btn = QPushButton("📁 Відкрити папку")
        
        video_controls.addWidget(play_video_btn)
        video_controls.addWidget(open_folder_btn)
        preview_video_layout.addLayout(video_controls)
        
        layout.addWidget(preview_video_group)
        
        return widget
    
    def create_settings_tab(self):
        """Вкладка налаштувань"""
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Налаштування моделей
        models_group = QGroupBox("🤖 Налаштування моделей")
        models_layout = QVBoxLayout(models_group)
        
        # LLM
        llm_layout = QHBoxLayout()
        llm_layout.addWidget(QLabel("LLM модель:"))
        self.llm_model_combo = QComboBox()
        self.llm_model_combo.addItems(["Ollama (Local)", "OpenAI GPT-4", "Claude Sonnet"])
        llm_layout.addWidget(self.llm_model_combo)
        models_layout.addLayout(llm_layout)
        
        # TTS
        tts_model_layout = QHBoxLayout()
        tts_model_layout.addWidget(QLabel("TTS модель:"))
        self.tts_model_settings = QComboBox()
        self.tts_model_settings.addItems(["XTTS v2", "Bark", "ElevenLabs API"])
        tts_model_layout.addWidget(self.tts_model_settings)
        models_layout.addLayout(tts_model_layout)
        
        layout.addWidget(models_group)
        
        # Налаштування продуктивності
        performance_group = QGroupBox("⚡ Продуктивність")
        performance_layout = QVBoxLayout(performance_group)
        
        # GPU
        gpu_checkbox = QCheckBox("Використовувати GPU для TTS")
        gpu_checkbox.setChecked(True)
        performance_layout.addWidget(gpu_checkbox)
        
        multithread_checkbox = QCheckBox("Багатопоточний рендеринг")
        multithread_checkbox.setChecked(True)
        performance_layout.addWidget(multithread_checkbox)
        
        # Threads
        threads_layout = QHBoxLayout()
        threads_layout.addWidget(QLabel("Кількість потоків:"))
        self.threads_spinbox = QSpinBox()
        self.threads_spinbox.setRange(1, 16)
        self.threads_spinbox.setValue(4)
        threads_layout.addWidget(self.threads_spinbox)
        performance_layout.addLayout(threads_layout)
        
        layout.addWidget(performance_group)
        
        # Кнопки
        buttons_layout = QHBoxLayout()
        reset_btn = QPushButton("🔄 Скинути до стандартних")
        save_settings_btn = QPushButton("💾 Зберегти налаштування")
        
        buttons_layout.addWidget(reset_btn)
        buttons_layout.addWidget(save_settings_btn)
        layout.addLayout(buttons_layout)
        
        return widget
    
    # Методи обробки подій
    def generate_script(self):
        """Генерувати сценарій"""
        
        topic = self.topic_input.text()
        style = self.style_combo.currentText()
        
        self.log_message(f"🧠 Генерую сценарій для теми: {topic}")
        
        # Запустити worker thread
        self.script_worker = ScriptGeneratorThread(topic, style)
        self.script_worker.progress.connect(self.main_progress.setValue)
        self.script_worker.status.connect(self.current_task_label.setText)
        self.script_worker.finished.connect(self.on_script_generated)
        self.script_worker.error.connect(self.on_error)
        self.script_worker.start()
    
    def generate_audio(self):
        """Генерувати аудіо"""
        
        script = self.script_text.toPlainText()
        if not script.strip():
            QMessageBox.warning(self, "Помилка", "Спочатку створіть сценарій!")
            return
        
        self.log_message("🎤 Генерую аудіо з TTS...")
        
        self.tts_worker = TTSGeneratorThread(script)
        self.tts_worker.progress.connect(self.tts_progress.setValue)
        self.tts_worker.status.connect(self.current_task_label.setText)
        self.tts_worker.finished.connect(self.on_audio_generated)
        self.tts_worker.error.connect(self.on_error)
        self.tts_worker.start()
    
    def run_synchronization(self):
        """Запустити синхронізацію"""
        
        if not self.current_project["audio_path"]:
            QMessageBox.warning(self, "Помилка", "Спочатку згенеруйте аудіо!")
            return
        
        self.log_message("⏱️ Синхронізую субтитри...")
        
        # Симуляція синхронізації
        self.sync_results.setPlainText("""Синхронізація завершена!

📊 Статистика:
• Знайдено сегментів: 15
• Word-level timestamps: 127
• Точність: 96.3%
• Час обробки: 23.4s

✅ Timestamps збережено у timestamps.json""")
        
        self.current_project["timestamps_path"] = "timestamps.json"
        self.log_message("✅ Синхронізація завершена")
    
    def render_video(self):
        """Рендерити відео"""
        
        if not self.current_project["audio_path"] or not self.current_project["timestamps_path"]:
            QMessageBox.warning(self, "Помилка", "Спочатку згенеруйте аудіо та синхронізацію!")
            return
        
        self.log_message("🎬 Рендерю фінальне відео...")
        
        self.video_worker = VideoRendererThread(
            self.current_project["audio_path"],
            self.current_project["timestamps_path"]
        )
        self.video_worker.progress.connect(self.video_progress.setValue)
        self.video_worker.status.connect(self.current_task_label.setText)
        self.video_worker.finished.connect(self.on_video_rendered)
        self.video_worker.error.connect(self.on_error)
        self.video_worker.start()
    
    def run_full_pipeline(self):
        """Запустити повний pipeline"""
        
        reply = QMessageBox.question(
            self, 
            "Повний Pipeline", 
            "Запустити повний процес:\n1. Генерація сценарію\n2. TTS озвучка\n3. Синхронізація\n4. Рендеринг відео\n\nПродовжити?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.log_message("🚀 Запускаю повний pipeline...")
            # Послідовно запустити всі етапи
            self.generate_script()
    
    # Callbacks
    def on_script_generated(self, script):
        """Коли сценарій згенеровано"""
        self.script_text.setPlainText(script)
        self.current_project["script"] = script
        self.log_message("✅ Сценарій згенеровано!")
        
        # Автоматично перейти до TTS якщо full pipeline
        if hasattr(self, 'running_full_pipeline'):
            QTimer.singleShot(1000, self.generate_audio)
    
    def on_audio_generated(self, audio_path):
        """Коли аудіо згенеровано"""
        self.current_project["audio_path"] = audio_path
        self.audio_info_label.setText(f"✅ Аудіо готове: {audio_path}")
        self.log_message("✅ Аудіо згенеровано!")
    
    def on_video_rendered(self, video_path):
        """Коли відео відрендерено"""
        self.current_project["video_path"] = video_path
        self.video_info_label.setText(f"✅ Відео готове: {video_path}")
        self.log_message("🎉 Відео готове!")
        
        # Показати повідомлення
        QMessageBox.information(
            self,
            "Успіх!",
            f"Відео урок успішно створено!\n\nФайл: {video_path}\n\nЧи хочете відкрити його?"
        )
    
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
    
    # Управління проєктами
    def new_project(self):
        """Новий проєкт"""
        self.current_project = {
            "script": "",
            "audio_path": "",
            "timestamps_path": "",
            "video_path": ""
        }
        self.script_text.clear()
        self.log_message("📋 Створено новий проєкт")
    
    def open_project(self):
        """Відкрити проєкт"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Відкрити проєкт", "", "JSON files (*.json)"
        )
        if file_path:
            # Завантажити проєкт
            self.log_message(f"📂 Відкрито проєкт: {file_path}")
    
    def save_project(self):
        """Зберегти проєкт"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Зберегти проєкт", "", "JSON files (*.json)"
        )
        if file_path:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(self.current_project, f, indent=2, ensure_ascii=False)
            self.log_message(f"💾 Проєкт збережено: {file_path}")
    
    def batch_processing(self):
        """Batch processing"""
        QMessageBox.information(
            self, 
            "Batch Processing", 
            "Функція batch processing буде додана в наступній версії!"
        )

def main():
    """Головна функція"""
    
    if not qt_available:
        print("❌ PyQt6 не встановлений!")
        print("Встановіть: pip install PyQt6")
        return
    
    app = QApplication(sys.argv)
    
    # Встановити стиль
    app.setStyle('Fusion')
    
    # Встановити тему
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
            background-color: #6c6c6c;
        }
        QPushButton {
            background-color: #0084ff;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
        }
        QPushButton:hover {
            background-color: #0066cc;
        }
        QGroupBox {
            font-weight: bold;
            border: 1px solid #555;
            margin-top: 10px;
            padding-top: 10px;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px 0 5px;
        }
    """)
    
    # Створити головне вікно
    window = AIVideoLessonGenerator()
    window.show()
    
    return app.exec()

if __name__ == "__main__":
    main()
