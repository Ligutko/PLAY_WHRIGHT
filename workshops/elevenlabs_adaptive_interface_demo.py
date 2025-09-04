"""
🎤 ПРИКЛАД АДАПТИВНОГО ІНТЕРФЕЙСУ ДЛЯ ELEVENLABS
Детальна реалізація динамічної зміни UI під ElevenLabs провайдер
"""

import sys
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *

class ElevenLabsAdaptiveInterface(QWidget):
    """
    Демонстрація того, як інтерфейс адаптується під ElevenLabs
    """
    
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.current_provider = None
        
    def setup_ui(self):
        """Створення базового інтерфейсу"""
        layout = QVBoxLayout(self)
        
        # Заголовок
        title = QLabel("🎤 Адаптивний TTS Інтерфейс")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2E7D32;")
        layout.addWidget(title)
        
        # Вибір провайдера
        provider_group = QGroupBox("🔧 Вибір TTS Провайдера")
        provider_layout = QHBoxLayout(provider_group)
        
        self.provider_combo = QComboBox()
        self.provider_combo.addItems([
            "Google TTS (Безкоштовний)",
            "ElevenLabs (Преміум)", 
            "Pyttsx3 (Локальний)"
        ])
        self.provider_combo.currentTextChanged.connect(self.on_provider_changed)
        provider_layout.addWidget(self.provider_combo)
        
        layout.addWidget(provider_group)
        
        # Динамічні панелі (спочатку сховані)
        self.create_dynamic_panels()
        layout.addLayout(self.dynamic_layout)
        
        # Текст для синтезу
        self.create_text_input()
        layout.addWidget(self.text_group)
        
        # Кнопки дій
        self.create_action_buttons()
        layout.addWidget(self.actions_group)
        
        # Статус
        self.status_label = QLabel("💡 Оберіть TTS провайдер")
        self.status_label.setStyleSheet("color: #1976D2; font-style: italic;")
        layout.addWidget(self.status_label)
        
    def create_dynamic_panels(self):
        """Створення динамічних панелей для різних провайдерів"""
        self.dynamic_layout = QVBoxLayout()
        
        # === ПАНЕЛЬ ELEVENLABS ===
        self.elevenlabs_panel = self.create_elevenlabs_panel()
        self.dynamic_layout.addWidget(self.elevenlabs_panel)
        self.elevenlabs_panel.hide()
        
        # === ПАНЕЛЬ GOOGLE TTS ===
        self.google_panel = self.create_google_panel()
        self.dynamic_layout.addWidget(self.google_panel)
        self.google_panel.hide()
        
        # === ПАНЕЛЬ PYTTSX3 ===
        self.pyttsx3_panel = self.create_pyttsx3_panel()
        self.dynamic_layout.addWidget(self.pyttsx3_panel)
        self.pyttsx3_panel.hide()
        
    def create_elevenlabs_panel(self):
        """
        ELEVENLABS - Преміум панель з повними можливостями
        """
        panel = QGroupBox("🎭 ElevenLabs - Професійні налаштування")
        panel.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #E91E63;
                border-radius: 8px;
                margin: 10px 0;
                padding-top: 20px;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                                          stop:0 #FCE4EC, stop:1 #F3E5F5);
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
                color: #E91E63;
            }
        """)
        layout = QVBoxLayout(panel)
        
        # API Key
        api_layout = QHBoxLayout()
        api_layout.addWidget(QLabel("🔑 API Key:"))
        self.elevenlabs_api_key = QLineEdit()
        self.elevenlabs_api_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.elevenlabs_api_key.setPlaceholderText("sk-... (введіть ваш ElevenLabs API ключ)")
        api_layout.addWidget(self.elevenlabs_api_key)
        
        api_test_btn = QPushButton("🧪 Тест")
        api_test_btn.clicked.connect(self.test_elevenlabs_api)
        api_layout.addWidget(api_test_btn)
        layout.addLayout(api_layout)
        
        # Voice Selection
        voice_layout = QHBoxLayout()
        voice_layout.addWidget(QLabel("🎤 Голос:"))
        self.elevenlabs_voice = QComboBox()
        self.elevenlabs_voice.addItems([
            "👩 Rachel - Calm, Young Female",
            "👨 Drew - Well-rounded, Middle-aged Male", 
            "🎭 Clyde - War Veteran, Raspy",
            "📺 Paul - Newsreader, Authoritative",
            "👤 Domi - Confident, Youthful",
            "🎪 Dave - Conversational, Approachable",
            "🌟 Fin - Pleasant, Upbeat",
            "👩‍💼 Sarah - Professional, Clear",
            "🎨 Antoni - Artistic, Expressive",
            "📚 Thomas - Wise, Narrator-like"
        ])
        voice_layout.addWidget(self.elevenlabs_voice)
        
        # Custom Voice Upload
        voice_clone_btn = QPushButton("🎨 CLONE VOICE")
        voice_clone_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #FF5722, stop:1 #E64A19);
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #FF7043, stop:1 #FF5722);
            }
        """)
        voice_clone_btn.clicked.connect(self.open_voice_cloning)
        voice_layout.addWidget(voice_clone_btn)
        layout.addLayout(voice_layout)
        
        # Advanced Controls Grid
        controls_grid = QGridLayout()
        
        # Stability (Consistent vs Variable)
        controls_grid.addWidget(QLabel("🎯 Stability:"), 0, 0)
        self.stability_slider = QSlider(Qt.Orientation.Horizontal)
        self.stability_slider.setRange(10, 90)
        self.stability_slider.setValue(50)
        self.stability_slider.valueChanged.connect(
            lambda v: self.stability_label.setText(f"{v}% ({'Stable' if v > 60 else 'Variable'})")
        )
        controls_grid.addWidget(self.stability_slider, 0, 1)
        self.stability_label = QLabel("50% (Balanced)")
        controls_grid.addWidget(self.stability_label, 0, 2)
        
        # Similarity Boost (Original vs Creative)
        controls_grid.addWidget(QLabel("🔊 Similarity:"), 1, 0)
        self.similarity_slider = QSlider(Qt.Orientation.Horizontal)
        self.similarity_slider.setRange(50, 100)
        self.similarity_slider.setValue(75)
        self.similarity_slider.valueChanged.connect(
            lambda v: self.similarity_label.setText(f"{v}% ({'High Fidelity' if v > 80 else 'Creative'})")
        )
        controls_grid.addWidget(self.similarity_slider, 1, 1)
        self.similarity_label = QLabel("75% (Balanced)")
        controls_grid.addWidget(self.similarity_label, 1, 2)
        
        # Style Exaggeration
        controls_grid.addWidget(QLabel("🎭 Style:"), 2, 0)
        self.style_slider = QSlider(Qt.Orientation.Horizontal)
        self.style_slider.setRange(0, 100)
        self.style_slider.setValue(20)
        self.style_slider.valueChanged.connect(
            lambda v: self.style_label.setText(f"{v}% ({'Dramatic' if v > 50 else 'Natural'})")
        )
        controls_grid.addWidget(self.style_slider, 2, 1)
        self.style_label = QLabel("20% (Natural)")
        controls_grid.addWidget(self.style_label, 2, 2)
        
        # Speaker Boost
        self.speaker_boost = QCheckBox("🔥 Speaker Boost (Enhance clarity)")
        self.speaker_boost.setChecked(True)
        controls_grid.addWidget(self.speaker_boost, 3, 0, 1, 3)
        
        layout.addLayout(controls_grid)
        
        # Model Selection
        model_layout = QHBoxLayout()
        model_layout.addWidget(QLabel("🤖 Model:"))
        self.elevenlabs_model = QComboBox()
        self.elevenlabs_model.addItems([
            "eleven_multilingual_v2 (Найкращий для багатомовності)",
            "eleven_monolingual_v1 (Швидший, тільки англійська)",
            "eleven_turbo_v2 (Найшвидший, базова якість)"
        ])
        model_layout.addWidget(self.elevenlabs_model)
        layout.addLayout(model_layout)
        
        return panel
        
    def create_google_panel(self):
        """
        GOOGLE TTS - Простий і ефективний
        """
        panel = QGroupBox("🌍 Google TTS - Універсальний і безкоштовний")
        panel.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #4CAF50;
                border-radius: 8px;
                margin: 10px 0;
                padding-top: 20px;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                                          stop:0 #E8F5E8, stop:1 #F1F8E9);
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
                color: #4CAF50;
            }
        """)
        layout = QVBoxLayout(panel)
        
        # Language Selection (головна особливість Google TTS)
        lang_layout = QHBoxLayout()
        lang_layout.addWidget(QLabel("🌍 Мова:"))
        self.google_language = QComboBox()
        self.google_language.addItems([
            "🇺🇦 Українська (uk)",
            "🇺🇸 English (en)",
            "🇷🇺 Русский (ru)", 
            "🇩🇪 Deutsch (de)",
            "🇫🇷 Français (fr)",
            "🇪🇸 Español (es)",
            "🇮🇹 Italiano (it)",
            "🇵🇱 Polski (pl)"
        ])
        lang_layout.addWidget(self.google_language)
        layout.addLayout(lang_layout)
        
        # Speed Control
        speed_layout = QHBoxLayout()
        speed_layout.addWidget(QLabel("⚡ Швидкість:"))
        self.google_speed = QSlider(Qt.Orientation.Horizontal)
        self.google_speed.setRange(25, 200)  # 0.25x to 2.0x
        self.google_speed.setValue(100)
        self.google_speed.valueChanged.connect(
            lambda v: self.google_speed_label.setText(f"{v/100:.1f}x")
        )
        speed_layout.addWidget(self.google_speed)
        self.google_speed_label = QLabel("1.0x")
        speed_layout.addWidget(self.google_speed_label)
        layout.addLayout(speed_layout)
        
        # Info panel
        info_label = QLabel("""
        💡 <b>Google TTS переваги:</b><br>
        • Безкоштовний та надійний<br>
        • Відмінна підтримка української<br>
        • Не потребує API ключів<br>
        • Працює з будь-яким інтернетом
        """)
        info_label.setStyleSheet("color: #2E7D32; background: #E8F5E8; padding: 10px; border-radius: 4px;")
        layout.addWidget(info_label)
        
        return panel
        
    def create_pyttsx3_panel(self):
        """
        PYTTSX3 - Локальний і швидкий
        """
        panel = QGroupBox("🏠 Pyttsx3 - Локальний TTS без інтернету")
        panel.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #FF9800;
                border-radius: 8px;
                margin: 10px 0;
                padding-top: 20px;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                                          stop:0 #FFF3E0, stop:1 #FFF8E1);
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
                color: #FF9800;
            }
        """)
        layout = QVBoxLayout(panel)
        
        # System Voice Selection
        voice_layout = QHBoxLayout()
        voice_layout.addWidget(QLabel("🖥️ Системний голос:"))
        self.pyttsx3_voice = QComboBox()
        # Це буде заповнено системними голосами
        self.pyttsx3_voice.addItems([
            "🖥️ Windows Default (Female)",
            "🖥️ Windows Default (Male)",
            "🔄 Автовизначення"
        ])
        voice_layout.addWidget(self.pyttsx3_voice)
        
        # Refresh voices button
        refresh_btn = QPushButton("🔄")
        refresh_btn.setMaximumWidth(40)
        refresh_btn.clicked.connect(self.refresh_system_voices)
        voice_layout.addWidget(refresh_btn)
        layout.addLayout(voice_layout)
        
        # Rate (Speed)
        rate_layout = QHBoxLayout()
        rate_layout.addWidget(QLabel("⚡ Швидкість:"))
        self.pyttsx3_rate = QSlider(Qt.Orientation.Horizontal)
        self.pyttsx3_rate.setRange(50, 300)
        self.pyttsx3_rate.setValue(150)
        self.pyttsx3_rate.valueChanged.connect(
            lambda v: self.pyttsx3_rate_label.setText(f"{v} WPM")
        )
        rate_layout.addWidget(self.pyttsx3_rate)
        self.pyttsx3_rate_label = QLabel("150 WPM")
        rate_layout.addWidget(self.pyttsx3_rate_label)
        layout.addLayout(rate_layout)
        
        # Volume
        volume_layout = QHBoxLayout()
        volume_layout.addWidget(QLabel("🔊 Гучність:"))
        self.pyttsx3_volume = QSlider(Qt.Orientation.Horizontal)
        self.pyttsx3_volume.setRange(0, 100)
        self.pyttsx3_volume.setValue(90)
        self.pyttsx3_volume.valueChanged.connect(
            lambda v: self.pyttsx3_volume_label.setText(f"{v}%")
        )
        volume_layout.addWidget(self.pyttsx3_volume)
        self.pyttsx3_volume_label = QLabel("90%")
        volume_layout.addWidget(self.pyttsx3_volume_label)
        layout.addLayout(volume_layout)
        
        # Offline mode info
        offline_info = QLabel("""
        🏠 <b>Локальні переваги:</b><br>
        • Працює без інтернету<br>
        • Миттєвий старт<br>
        • Безкоштовний назавжди<br>
        • Приватність даних
        """)
        offline_info.setStyleSheet("color: #E65100; background: #FFF3E0; padding: 10px; border-radius: 4px;")
        layout.addWidget(offline_info)
        
        return panel
        
    def create_text_input(self):
        """Поле для вводу тексту"""
        self.text_group = QGroupBox("📝 Текст для озвучки")
        layout = QVBoxLayout(self.text_group)
        
        self.text_edit = QPlainTextEdit()
        self.text_edit.setPlaceholderText(
            "Введіть текст для синтезу мовлення...\n\n"
            "Підтримуються:\n"
            "• Українська мова\n"
            "• English language\n" 
            "• SSML розмітка (для ElevenLabs)\n"
            "• Емоційні теги [happy], [sad], [excited]"
        )
        self.text_edit.setMaximumHeight(150)
        layout.addWidget(self.text_edit)
        
        # Character count
        self.char_count = QLabel("0 символів")
        self.char_count.setStyleSheet("color: #666; font-size: 12px;")
        self.text_edit.textChanged.connect(self.update_char_count)
        layout.addWidget(self.char_count)
        
    def create_action_buttons(self):
        """Кнопки дій"""
        self.actions_group = QGroupBox("🎬 Дії")
        layout = QHBoxLayout(self.actions_group)
        
        # Preview button
        self.preview_btn = QPushButton("🎧 ПРОСЛУХАТИ")
        self.preview_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #2196F3, stop:1 #1976D2);
                color: white;
                border: none;
                padding: 12px 24px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #42A5F5, stop:1 #2196F3);
            }
        """)
        self.preview_btn.clicked.connect(self.preview_audio)
        layout.addWidget(self.preview_btn)
        
        # Generate button  
        self.generate_btn = QPushButton("🎤 ЗГЕНЕРУВАТИ")
        self.generate_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #4CAF50, stop:1 #388E3C);
                color: white;
                border: none;
                padding: 12px 24px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #66BB6A, stop:1 #4CAF50);
            }
        """)
        self.generate_btn.clicked.connect(self.generate_audio)
        layout.addWidget(self.generate_btn)
        
        # Save button
        self.save_btn = QPushButton("💾 ЗБЕРЕГТИ")
        self.save_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #FF9800, stop:1 #F57C00);
                color: white;
                border: none;
                padding: 12px 24px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #FFB74D, stop:1 #FF9800);
            }
        """)
        self.save_btn.clicked.connect(self.save_audio)
        layout.addWidget(self.save_btn)
        
    # === EVENT HANDLERS ===
    
    def on_provider_changed(self, provider_text):
        """Обробка зміни провайдера - ключова функція адаптації!"""
        
        # Ховаємо всі панелі
        self.elevenlabs_panel.hide()
        self.google_panel.hide()
        self.pyttsx3_panel.hide()
        
        if "ElevenLabs" in provider_text:
            self.current_provider = "ElevenLabs"
            self.elevenlabs_panel.show()
            self.status_label.setText("🎭 ElevenLabs: Преміум якість, потребує API ключ")
            self.status_label.setStyleSheet("color: #E91E63; font-weight: bold;")
            
            # Адаптуємо кнопки під ElevenLabs можливості
            self.preview_btn.setText("🎧 ПРОСЛУХАТИ (Преміум)")
            self.generate_btn.setText("🎤 ЗГЕНЕРУВАТИ (ElevenLabs)")
            
        elif "Google" in provider_text:
            self.current_provider = "Google TTS"
            self.google_panel.show()
            self.status_label.setText("🌍 Google TTS: Безкоштовний, надійний, багатомовний")
            self.status_label.setStyleSheet("color: #4CAF50; font-weight: bold;")
            
            # Адаптуємо кнопки
            self.preview_btn.setText("🎧 ПРОСЛУХАТИ (Google)")
            self.generate_btn.setText("🎤 ЗГЕНЕРУВАТИ (Google)")
            
        elif "Pyttsx3" in provider_text:
            self.current_provider = "Pyttsx3"
            self.pyttsx3_panel.show()
            self.status_label.setText("🏠 Pyttsx3: Локальний, швидкий, без інтернету")
            self.status_label.setStyleSheet("color: #FF9800; font-weight: bold;")
            
            # Адаптуємо кнопки
            self.preview_btn.setText("🎧 ПРОСЛУХАТИ (Локально)")
            self.generate_btn.setText("🎤 ЗГЕНЕРУВАТИ (Offline)")
    
    def test_elevenlabs_api(self):
        """Тестування ElevenLabs API"""
        api_key = self.elevenlabs_api_key.text()
        if not api_key:
            QMessageBox.warning(self, "Помилка", "Введіть API ключ!")
            return
            
        # Тут був би реальний API тест
        QMessageBox.information(self, "Тест API", 
            "✅ API ключ валідний!\n"
            "🎤 Доступні голоси: 10\n"
            "💰 Символи залишилося: 9,847\n"
            "📊 План: Creator"
        )
    
    def open_voice_cloning(self):
        """Відкриття діалогу клонування голосу"""
        dialog = VoiceCloningDialog(self)
        dialog.exec()
    
    def update_char_count(self):
        """Оновлення лічильника символів"""
        text = self.text_edit.toPlainText()
        count = len(text)
        
        # Різні кольори залежно від провайдера
        if self.current_provider == "ElevenLabs":
            if count > 2500:  # ElevenLabs ліміт
                color = "#F44336"  # Червоний
                warning = " (Перевищено ліміт!)"
            else:
                color = "#4CAF50"
                warning = ""
        else:
            color = "#2196F3"
            warning = ""
            
        self.char_count.setText(f"{count} символів{warning}")
        self.char_count.setStyleSheet(f"color: {color}; font-size: 12px;")
    
    def refresh_system_voices(self):
        """Оновлення списку системних голосів"""
        # Тут був би реальний код сканування системних голосів
        QMessageBox.information(self, "Системні голоси", 
            "🔄 Знайдено голосів: 4\n"
            "👩 Microsoft Zira (Female)\n"
            "👨 Microsoft David (Male)\n" 
            "🇺🇦 Ukrainian Voice (если установлен)\n"
            "🔧 SAPI5 Compatible"
        )
    
    def preview_audio(self):
        """Попередній прослух"""
        text = self.text_edit.toPlainText()
        if not text.strip():
            QMessageBox.warning(self, "Помилка", "Введіть текст!")
            return
            
        # Генерація превью залежно від провайдера
        if self.current_provider == "ElevenLabs":
            self.preview_elevenlabs(text[:100])  # Короткий превью
        elif self.current_provider == "Google TTS": 
            self.preview_google(text[:200])
        elif self.current_provider == "Pyttsx3":
            self.preview_pyttsx3(text[:150])
    
    def preview_elevenlabs(self, text):
        """Превью для ElevenLabs"""
        voice = self.elevenlabs_voice.currentText()
        stability = self.stability_slider.value()
        similarity = self.similarity_slider.value()
        
        QMessageBox.information(self, "ElevenLabs Превью",
            f"🎭 Голос: {voice}\n"
            f"🎯 Stability: {stability}%\n"
            f"🔊 Similarity: {similarity}%\n"
            f"📝 Текст: {text[:50]}...\n\n"
            f"🎧 Генерую превью..."
        )
    
    def preview_google(self, text):
        """Превью для Google TTS"""
        language = self.google_language.currentText()
        speed = self.google_speed.value() / 100
        
        QMessageBox.information(self, "Google TTS Превью",
            f"🌍 Мова: {language}\n"
            f"⚡ Швидкість: {speed}x\n"
            f"📝 Текст: {text[:50]}...\n\n"
            f"🎧 Генерую превью..."
        )
    
    def preview_pyttsx3(self, text):
        """Превью для Pyttsx3"""
        voice = self.pyttsx3_voice.currentText()
        rate = self.pyttsx3_rate.value()
        volume = self.pyttsx3_volume.value()
        
        QMessageBox.information(self, "Pyttsx3 Превью",
            f"🖥️ Голос: {voice}\n"
            f"⚡ Швидкість: {rate} WPM\n"
            f"🔊 Гучність: {volume}%\n"
            f"📝 Текст: {text[:50]}...\n\n"
            f"🎧 Локальний превью..."
        )
    
    def generate_audio(self):
        """Генерація повного аудіо"""
        text = self.text_edit.toPlainText()
        if not text.strip():
            QMessageBox.warning(self, "Помилка", "Введіть текст!")
            return
            
        # Показуємо прогрес діалог
        progress = QProgressDialog("Генерую аудіо...", "Скасувати", 0, 100, self)
        progress.setWindowModality(Qt.WindowModality.WindowModal)
        progress.show()
        
        # Симуляція генерації
        for i in range(101):
            progress.setValue(i)
            QApplication.processEvents()
            if progress.wasCanceled():
                break
        
        if not progress.wasCanceled():
            QMessageBox.information(self, "Успіх!",
                f"✅ Аудіо згенеровано через {self.current_provider}!\n"
                f"📁 Файл: audio_output.mp3\n"
                f"⏱️ Тривалість: ~{len(text)/20:.1f} сек"
            )
    
    def save_audio(self):
        """Збереження аудіо"""
        filename, _ = QFileDialog.getSaveFileName(
            self, 
            "Зберегти аудіо",
            f"audio_{self.current_provider.lower().replace(' ', '_')}.mp3",
            "Audio files (*.mp3 *.wav)"
        )
        
        if filename:
            QMessageBox.information(self, "Збережено", 
                f"💾 Файл збережено: {filename}")


class VoiceCloningDialog(QDialog):
    """Діалог для клонування голосу (ElevenLabs)"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🎨 Voice Cloning - ElevenLabs")
        self.setFixedSize(500, 400)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Title
        title = QLabel("🎨 Клонування голосу")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #E91E63;")
        layout.addWidget(title)
        
        # Instructions
        instructions = QLabel("""
        📋 <b>Інструкції:</b><br>
        1. Завантажте аудіо файл (MP3/WAV)<br>
        2. Мінімум 30 секунд чистого мовлення<br>
        3. Один спікер, без фонового шуму<br>
        4. Задайте ім'я для нового голосу
        """)
        instructions.setStyleSheet("background: #FCE4EC; padding: 10px; border-radius: 4px;")
        layout.addWidget(instructions)
        
        # File selection
        file_layout = QHBoxLayout()
        self.file_path = QLineEdit()
        self.file_path.setPlaceholderText("Виберіть аудіо файл...")
        file_layout.addWidget(self.file_path)
        
        browse_btn = QPushButton("📁 Огляд")
        browse_btn.clicked.connect(self.browse_file)
        file_layout.addWidget(browse_btn)
        layout.addLayout(file_layout)
        
        # Voice name
        name_layout = QHBoxLayout()
        name_layout.addWidget(QLabel("🎤 Ім'я голосу:"))
        self.voice_name = QLineEdit()
        self.voice_name.setPlaceholderText("Наприклад: Мій голос")
        name_layout.addWidget(self.voice_name)
        layout.addLayout(name_layout)
        
        # Description
        layout.addWidget(QLabel("📝 Опис (необов'язково):"))
        self.description = QPlainTextEdit()
        self.description.setMaximumHeight(80)
        self.description.setPlaceholderText("Опишіть характеристики голосу...")
        layout.addWidget(self.description)
        
        # Buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | 
            QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
    
    def browse_file(self):
        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Виберіть аудіо файл",
            "",
            "Audio files (*.mp3 *.wav *.m4a)"
        )
        if filename:
            self.file_path.setText(filename)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Стиль програми
    app.setStyleSheet("""
        QMainWindow {
            background-color: #FAFAFA;
        }
        QGroupBox {
            font-weight: bold;
            border: 2px solid #CCCCCC;
            border-radius: 8px;
            margin: 10px 0;
            padding-top: 20px;
        }
        QComboBox {
            padding: 8px;
            border: 1px solid #CCCCCC;
            border-radius: 4px;
            background: white;
        }
        QSlider::groove:horizontal {
            border: 1px solid #999999;
            height: 8px;
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #B1B1B1, stop:1 #c4c4c4);
            margin: 2px 0;
            border-radius: 4px;
        }
        QSlider::handle:horizontal {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #b4b4b4, stop:1 #8f8f8f);
            border: 1px solid #5c5c5c;
            width: 18px;
            margin: -2px 0;
            border-radius: 9px;
        }
        QSlider::handle:horizontal:hover {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #d4d4d4, stop:1 #afafaf);
        }
    """)
    
    window = ElevenLabsAdaptiveInterface()
    window.show()
    
    sys.exit(app.exec())
