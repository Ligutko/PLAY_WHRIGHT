# 🎤 ЗВІТ ПРО АРХІТЕКТУРУ TTS СИСТЕМИ
## AI Video Lesson Generator v2.0 - Детальний аналіз озвучки

---

## 📋 ЗМІСТ
1. [Концепція системи](#концепція-системи)
2. [TTS Провайдери](#tts-провайдери)
3. [Адаптивний інтерфейс](#адаптивний-інтерфейс)
4. [Двомовна озвучка](#двомовна-озвучка)
5. [Інтеграція моделей](#інтеграція-моделей)
6. [Код реалізації](#код-реалізації)

---

## 🎯 КОНЦЕПЦІЯ СИСТЕМИ

### Основна ідея
Створити **універсальну TTS систему** з адаптивним інтерфейсом, що автоматично підлаштовується під обраний провайдер/модель і забезпечує:

- ✅ **Уніфікований досвід** для різних TTS провайдерів
- ✅ **Автоматичну адаптацію** інтерфейсу під можливості моделі
- ✅ **Двомовну генерацію** (українська + англійська)
- ✅ **Безшовну інтеграцію** з відео-генератором

### Архітектурний підхід
```
┌─────────────────────────────────────────────────────┐
│                    UI LAYER                         │
├─────────────────────────────────────────────────────┤
│              ADAPTIVE INTERFACE                     │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐   │
│  │ Basic Mode  │ │ Pro Mode    │ │ Expert Mode │   │
│  └─────────────┘ └─────────────┘ └─────────────┘   │
├─────────────────────────────────────────────────────┤
│                TTS MANAGER                          │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐   │
│  │ Google TTS  │ │ ElevenLabs  │ │ Local TTS   │   │
│  └─────────────┘ └─────────────┘ └─────────────┘   │
├─────────────────────────────────────────────────────┤
│               AUDIO PROCESSOR                       │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐   │
│  │   Mixing    │ │ Normalization│ │   Export    │   │
│  └─────────────┘ └─────────────┘ └─────────────┘   │
└─────────────────────────────────────────────────────┘
```

---

## 🎤 TTS ПРОВАЙДЕРИ

### 1. **Google TTS** (Безкоштовний)
```python
class GoogleTTS(TTSProvider):
    """
    Характеристики:
    - 🌍 100+ мов
    - 🇺🇦 Відмінна українська
    - 💰 Безкоштовний
    - 🌐 Потребує інтернет
    - ⚡ Швидкий
    """
    capabilities = {
        "languages": ["uk", "en", "ru", "de", "fr", "es", "it", "pl"],
        "voices": ["default"],  # Автоматичний вибір
        "speeds": [0.25, 0.5, 1.0, 1.5, 2.0],
        "formats": ["mp3"],
        "quality": "good",
        "cost": "free",
        "internet_required": True
    }
```

### 2. **ElevenLabs** (Преміум)
```python
class ElevenLabsTTS(TTSProvider):
    """
    Характеристики:
    - 🎭 Природні голоси
    - 🎪 Емоційна інтонація
    - 🔊 Висока якість
    - 💳 Платний
    - 🎨 Voice Cloning
    """
    capabilities = {
        "languages": ["en", "es", "fr", "de", "it", "pl", "hi"],
        "voices": [
            "Rachel", "Drew", "Clyde", "Paul", "Domi",
            "Dave", "Fin", "Sarah", "Antoni", "Thomas"
        ],
        "emotions": ["neutral", "happy", "sad", "angry", "excited"],
        "speeds": [0.5, 0.75, 1.0, 1.25, 1.5],
        "stability": [0.1, 0.3, 0.5, 0.7, 0.9],
        "similarity": [0.5, 0.75, 1.0],
        "formats": ["mp3", "wav"],
        "quality": "excellent",
        "cost": "paid",
        "voice_cloning": True
    }
```

### 3. **Pyttsx3** (Локальний)
```python
class LocalPyttsx3TTS(TTSProvider):
    """
    Характеристики:
    - 🏠 Локальний
    - 💰 Безкоштовний
    - 🌐 Без інтернету
    - 🖥️ Системні голоси
    - ⚡ Миттєвий
    """
    capabilities = {
        "languages": ["en", "uk-system"],  # Залежить від ОС
        "voices": ["male", "female"],  # Системні
        "speeds": [50, 100, 150, 200, 250, 300],
        "formats": ["wav"],
        "quality": "basic",
        "cost": "free",
        "internet_required": False
    }
```

---

## 🎛️ АДАПТИВНИЙ ІНТЕРФЕЙС

### Концепція адаптації
Інтерфейс **динамічно змінюється** в залежності від обраного провайдера:

#### Приклад: Обрано **ElevenLabs**
```python
def adapt_interface_for_elevenlabs(self):
    """
    Адаптація інтерфейсу для ElevenLabs:
    ✅ Показати вибір голосів
    ✅ Додати емоційні налаштування
    ✅ Відкрити Voice Cloning
    ✅ Показати якісні настройки
    """
    
    # 1. Розширюємо панель голосів
    self.voice_panel.show()
    self.voice_combo.clear()
    self.voice_combo.addItems([
        "👩 Rachel (Calm Female)",
        "👨 Drew (Well-rounded Male)", 
        "🎭 Clyde (War Veteran)",
        "📺 Paul (Newsreader)",
        "👤 Custom Voice Clone"
    ])
    
    # 2. Додаємо емоційні налаштування
    self.emotion_panel.show()
    self.emotion_slider.setRange(0, 100)
    self.emotion_label.setText("🎭 Емоційність")
    
    # 3. Показуємо якісні параметри
    self.quality_panel.show()
    self.stability_slider.show()
    self.similarity_slider.show()
    
    # 4. Активуємо Voice Cloning
    self.voice_clone_btn.show()
    self.voice_clone_btn.setText("🎨 CLONE VOICE")
```

#### Приклад: Обрано **Google TTS**
```python
def adapt_interface_for_google(self):
    """
    Адаптація для Google TTS:
    ❌ Сховати голоси (автовибір)
    ❌ Прибрати емоції  
    ✅ Показати мови
    ✅ Простий швидкість-слайдер
    """
    
    # 1. Спрощуємо інтерфейс
    self.voice_panel.hide()
    self.emotion_panel.hide()
    self.quality_panel.hide()
    
    # 2. Фокус на мовах
    self.language_panel.show()
    self.language_combo.clear()
    self.language_combo.addItems([
        "🇺🇦 Українська",
        "🇺🇸 English", 
        "🇷🇺 Русский",
        "🇩🇪 Deutsch"
    ])
    
    # 3. Простий speed control
    self.speed_panel.show()
    self.speed_slider.setRange(25, 200)  # 0.25x - 2.0x
```

### Динамічне меню опцій
```python
class AdaptiveMenuSystem:
    def update_menu_for_provider(self, provider_name):
        menu_configs = {
            "ElevenLabs": {
                "voice_options": True,
                "emotion_control": True, 
                "voice_cloning": True,
                "api_settings": True,
                "preview_modes": ["sentence", "paragraph", "full"]
            },
            
            "Google TTS": {
                "voice_options": False,
                "language_priority": True,
                "speed_control": True,
                "preview_modes": ["quick", "full"]
            },
            
            "Pyttsx3 Local": {
                "voice_options": "system_only",
                "offline_mode": True,
                "system_integration": True,
                "preview_modes": ["instant"]
            }
        }
```

---

## 🌍 ДВОМОВНА ОЗВУЧКА 

### Концепція
**Автоматична генерація** паралельного контенту українською та англійською з синхронізацією.

### Архітектура двомовності
```python
class BilingualTTSProcessor:
    """
    Двомовний процесор озвучки
    
    Етапи роботи:
    1. Аналіз тексту
    2. Сегментація по блокам
    3. Паралельна генерація
    4. Синхронізація
    5. Зведення фінального аудіо
    """
    
    def process_bilingual_script(self, script_text):
        # 1. Парсинг структури
        blocks = self.parse_script_structure(script_text)
        
        # 2. Створення паралельних версій
        ua_blocks = []
        en_blocks = []
        
        for block in blocks:
            if block.language == "ua":
                ua_blocks.append(block)
                en_blocks.append(self.translate_block(block, "en"))
            elif block.language == "en":
                en_blocks.append(block)
                ua_blocks.append(self.translate_block(block, "ua"))
        
        # 3. Генерація аудіо
        ua_audio = self.generate_audio_sequence(ua_blocks, "uk")
        en_audio = self.generate_audio_sequence(en_blocks, "en")
        
        # 4. Синхронізація та зведення
        return self.create_bilingual_mix(ua_audio, en_audio)
```

### Структура сценарію
```python
# Приклад двомовного сценарію
bilingual_script = """
[UA_INTRO]
Привіт! Сьогодні ми вивчаємо основи програмування.

[EN_INTRO] 
Hello! Today we're learning programming basics.

[UA_CONCEPT_1]
Змінна - це контейнер для зберігання даних.

[EN_CONCEPT_1]
A variable is a container for storing data.

[UA_EXAMPLE]
Наприклад: name = "Іван"

[EN_EXAMPLE]
For example: name = "John"
"""

class ScriptProcessor:
    def parse_bilingual_blocks(self, script):
        """
        Розбір на блоки з мітками мови
        """
        blocks = []
        lines = script.split('\n')
        
        current_block = None
        for line in lines:
            if line.startswith('[UA_'):
                current_block = {
                    'type': 'ukrainian',
                    'label': line[1:-1],
                    'content': ''
                }
            elif line.startswith('[EN_'):
                if current_block:
                    blocks.append(current_block)
                current_block = {
                    'type': 'english', 
                    'label': line[1:-1],
                    'content': ''
                }
            elif current_block and line.strip():
                current_block['content'] += line + ' '
        
        return blocks
```

### Режими двомовності
```python
class BilingualModes:
    """
    Різні режими двомовної озвучки
    """
    
    SEQUENTIAL = "sequential"      # UA → EN → UA → EN
    PARALLEL = "parallel"          # UA + EN одночасно  
    PICTURE_IN_PICTURE = "pip"     # Основна + фонова мова
    TRANSLATION_MODE = "translate" # Автопереклад
    
    def generate_sequential(self, blocks):
        """
        Послідовна озвучка: 
        спочатку український блок, потім англійський
        """
        audio_sequence = []
        
        for i in range(0, len(blocks), 2):
            ua_block = blocks[i]     # Український
            en_block = blocks[i+1]   # Англійський
            
            # Генеруємо аудіо
            ua_audio = self.tts_provider.synthesize(
                ua_block['content'], 
                language="uk"
            )
            en_audio = self.tts_provider.synthesize(
                en_block['content'], 
                language="en"
            )
            
            # Додаємо пауза між мовами
            pause = self.generate_silence(0.8)  # 0.8 секунди
            
            audio_sequence.extend([ua_audio, pause, en_audio, pause])
        
        return self.concatenate_audio(audio_sequence)
    
    def generate_parallel(self, ua_blocks, en_blocks):
        """
        Паралельна озвучка:
        дві доріжки одночасно (стерео)
        """
        ua_track = self.generate_mono_track(ua_blocks, "uk")
        en_track = self.generate_mono_track(en_blocks, "en")
        
        # Створюємо стерео: UA (лівий), EN (правий)
        stereo_audio = self.create_stereo(
            left_channel=ua_track,
            right_channel=en_track
        )
        
        return stereo_audio
```

---

## ⚙️ ІНТЕГРАЦІЯ МОДЕЛЕЙ

### Система завантаження моделей
```python
class ModelManager:
    """
    Менеджер моделей з автоматичним завантаженням
    """
    
    def __init__(self):
        self.models_cache = {}
        self.download_queue = []
        
    def ensure_model_available(self, provider, model_id):
        """
        Забезпечує доступність моделі
        """
        cache_key = f"{provider}_{model_id}"
        
        if cache_key not in self.models_cache:
            # Показуємо UI завантаження
            self.show_download_dialog(provider, model_id)
            
            # Завантажуємо модель
            model = self.download_model(provider, model_id)
            self.models_cache[cache_key] = model
            
        return self.models_cache[cache_key]
    
    def download_model(self, provider, model_id):
        """
        Завантаження моделі з progress bar
        """
        if provider == "ElevenLabs":
            # Для ElevenLabs тільки API ключ
            return {"type": "api", "endpoint": "https://api.elevenlabs.io"}
            
        elif provider == "HuggingFace":
            # Завантажуємо модель Coqui
            from TTS.api import TTS
            
            progress_callback = lambda p: self.update_progress(p)
            
            tts = TTS(
                model_name="tts_models/multilingual/multi-dataset/xtts_v2",
                progress_bar=True,
                progress_callback=progress_callback
            )
            
            return {"type": "local", "model": tts}
```

### Система конфігурації
```python
class ProviderConfig:
    """
    Конфігурації для різних провайдерів
    """
    
    CONFIGS = {
        "ElevenLabs": {
            "ui_mode": "professional",
            "requires_api_key": True,
            "voice_selection": True,
            "emotion_control": True,
            "quality_settings": True,
            "voice_cloning": True,
            
            "ui_elements": {
                "voice_combo": {
                    "visible": True,
                    "options": ["Rachel", "Drew", "Clyde", "Paul"]
                },
                "emotion_slider": {
                    "visible": True,
                    "range": [0, 100],
                    "default": 50
                },
                "stability_slider": {
                    "visible": True,
                    "range": [10, 90],
                    "default": 50
                },
                "similarity_slider": {
                    "visible": True,
                    "range": [50, 100], 
                    "default": 75
                }
            }
        },
        
        "Google TTS": {
            "ui_mode": "simple",
            "requires_api_key": False,
            "voice_selection": False,
            "language_priority": True,
            
            "ui_elements": {
                "language_combo": {
                    "visible": True,
                    "options": ["uk", "en", "ru", "de"]
                },
                "speed_slider": {
                    "visible": True,
                    "range": [25, 200],
                    "default": 100
                }
            }
        }
    }
```

---

## 💻 КОД РЕАЛІЗАЦІЇ

### 1. Головний TTS Manager
```python
class TTSManager:
    """
    Центральний менеджер TTS системи
    """
    
    def __init__(self):
        self.providers = {}
        self.active_provider = None
        self.ui_adapter = UIAdapter()
        
    def register_provider(self, provider):
        """Реєстрація TTS провайдера"""
        self.providers[provider.name] = provider
        
    def set_active_provider(self, provider_name):
        """Встановлення активного провайдера"""
        if provider_name in self.providers:
            self.active_provider = provider_name
            
            # Адаптуємо UI під провайдера
            self.ui_adapter.adapt_for_provider(
                self.providers[provider_name]
            )
            
            return True
        return False
    
    def synthesize(self, text, **kwargs):
        """Універсальний синтез через активного провайдера"""
        if not self.active_provider:
            raise Exception("Не вибрано TTS провайдер")
            
        provider = self.providers[self.active_provider]
        return provider.synthesize(text, **kwargs)
```

### 2. UI Adapter
```python
class UIAdapter:
    """
    Адаптер інтерфейсу під різні провайдери
    """
    
    def __init__(self, ui_manager):
        self.ui = ui_manager
        
    def adapt_for_provider(self, provider):
        """Адаптація UI під конкретного провайдера"""
        
        # Отримуємо конфігурацію провайдера
        config = provider.get_ui_config()
        
        # Адаптуємо елементи
        self.configure_voice_selection(config)
        self.configure_quality_controls(config) 
        self.configure_language_options(config)
        self.configure_advanced_features(config)
        
    def configure_voice_selection(self, config):
        """Налаштування вибору голосів"""
        if config.get("voice_selection", False):
            self.ui.voice_panel.show()
            self.ui.voice_combo.clear()
            
            voices = config.get("voices", [])
            for voice in voices:
                display_name = f"{voice['icon']} {voice['name']} ({voice['description']})"
                self.ui.voice_combo.addItem(display_name, voice['id'])
        else:
            self.ui.voice_panel.hide()
    
    def configure_quality_controls(self, config):
        """Налаштування контролів якості"""
        if config.get("quality_settings", False):
            self.ui.quality_panel.show()
            
            # Stability slider
            if "stability" in config:
                self.ui.stability_slider.setRange(
                    config["stability"]["min"],
                    config["stability"]["max"]
                )
                self.ui.stability_slider.setValue(
                    config["stability"]["default"]
                )
            
            # Similarity slider  
            if "similarity" in config:
                self.ui.similarity_slider.setRange(
                    config["similarity"]["min"],
                    config["similarity"]["max"]
                )
        else:
            self.ui.quality_panel.hide()
```

### 3. Двомовний генератор
```python
class BilingualAudioGenerator:
    """
    Генератор двомовних аудіо
    """
    
    def __init__(self, tts_manager):
        self.tts = tts_manager
        self.audio_processor = AudioProcessor()
        
    def generate_bilingual_lesson(self, script, mode="sequential"):
        """
        Генерація двомовного уроку
        
        Args:
            script: Текст сценарію з мітками
            mode: Режим генерації (sequential/parallel/pip)
        """
        
        # 1. Парсинг сценарію
        blocks = self.parse_script(script)
        
        # 2. Розділення на мови
        ua_blocks = [b for b in blocks if b['lang'] == 'ua']
        en_blocks = [b for b in blocks if b['lang'] == 'en']
        
        # 3. Генерація аудіо по блоках
        ua_audio_parts = []
        en_audio_parts = []
        
        for block in ua_blocks:
            audio = self.tts.synthesize(
                text=block['content'],
                language="uk",
                voice=self.get_ukrainian_voice()
            )
            ua_audio_parts.append({
                'audio': audio,
                'duration': self.get_audio_duration(audio),
                'label': block['label']
            })
            
        for block in en_blocks:
            audio = self.tts.synthesize(
                text=block['content'], 
                language="en",
                voice=self.get_english_voice()
            )
            en_audio_parts.append({
                'audio': audio,
                'duration': self.get_audio_duration(audio),
                'label': block['label']
            })
        
        # 4. Зведення в залежності від режиму
        if mode == "sequential":
            return self.create_sequential_mix(ua_audio_parts, en_audio_parts)
        elif mode == "parallel":
            return self.create_parallel_mix(ua_audio_parts, en_audio_parts)
        elif mode == "pip":
            return self.create_pip_mix(ua_audio_parts, en_audio_parts)
    
    def create_sequential_mix(self, ua_parts, en_parts):
        """
        Послідовне зведення: UA → EN → UA → EN
        """
        mixed_audio = []
        transition_sound = self.audio_processor.generate_transition()
        
        for i in range(max(len(ua_parts), len(en_parts))):
            # Український блок
            if i < len(ua_parts):
                mixed_audio.append(ua_parts[i]['audio'])
                mixed_audio.append(self.audio_processor.generate_pause(0.5))
            
            # Англійський блок  
            if i < len(en_parts):
                mixed_audio.append(transition_sound)
                mixed_audio.append(en_parts[i]['audio'])
                mixed_audio.append(self.audio_processor.generate_pause(1.0))
                
        return self.audio_processor.concatenate(mixed_audio)
```

### 4. Аудіо процесор
```python
class AudioProcessor:
    """
    Процесор для роботи з аудіо
    """
    
    def __init__(self):
        self.sample_rate = 22050
        self.channels = 2  # Стерео
        
    def normalize_audio(self, audio_data):
        """Нормалізація гучності"""
        max_val = np.max(np.abs(audio_data))
        if max_val > 0:
            return audio_data / max_val * 0.95
        return audio_data
    
    def generate_transition(self):
        """Генерація перехідного звуку між мовами"""
        # Легкий дзвіночок або тон
        duration = 0.3  # секунди
        frequency = 800  # Гц
        
        t = np.linspace(0, duration, int(self.sample_rate * duration))
        transition = np.sin(2 * np.pi * frequency * t) * np.exp(-t * 3)
        
        return self.normalize_audio(transition)
    
    def create_stereo_mix(self, left_audio, right_audio):
        """Створення стерео міксу"""
        max_length = max(len(left_audio), len(right_audio))
        
        # Доповнюємо до однакової довжини
        left_padded = np.pad(left_audio, (0, max_length - len(left_audio)))
        right_padded = np.pad(right_audio, (0, max_length - len(right_audio)))
        
        # Створюємо стерео
        stereo = np.column_stack((left_padded, right_padded))
        
        return stereo
    
    def apply_voice_effects(self, audio, voice_config):
        """Застосування голосових ефектів"""
        if voice_config.get("pitch_shift"):
            audio = self.pitch_shift(audio, voice_config["pitch_shift"])
            
        if voice_config.get("speed_change"):
            audio = self.speed_change(audio, voice_config["speed_change"])
            
        if voice_config.get("reverb"):
            audio = self.add_reverb(audio, voice_config["reverb"])
            
        return audio
```

---

## 🎯 ВИСНОВКИ

### Переваги системи:
1. **✅ Універсальність** - підтримка різних TTS провайдерів
2. **✅ Адаптивність** - інтерфейс підлаштовується під можливості
3. **✅ Двомовність** - автоматична генерація UA+EN контенту  
4. **✅ Якість** - від базової (безкоштовно) до преміум
5. **✅ Гнучкість** - різні режими зведення аудіо

### Технічні особливості:
- **Модульна архітектура** з можливістю додавання нових провайдерів
- **Асинхронна обробка** для великих текстів
- **Кешування** результатів для швидкості
- **Автоматична синхронізація** двомовного контенту

### Можливості розширення:
- Додавання нових TTS провайдерів (Azure, AWS Polly)
- Інтеграція з відео-редактором
- AI-переклад для автоматичної двомовності
- Система збереження голосових профілів

---

**📋 Цей звіт демонструє повну архітектуру TTS системи з адаптивним інтерфейсом та двомовними можливостями.**
