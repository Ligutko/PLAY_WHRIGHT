# 🎭 Двомовна озвучка одним голосом - Технічний звіт

## 📋 Завдання
**Реалізувати двомовну озвучку (українська + англійська) одним консистентним голосом за допомогою локальних моделей Hugging Face**

---

## 🎯 Топ рекомендації

### 1. **XTTS v2 (Coqui TTS)** - ⭐ НАЙКРАЩИЙ ВИБІР
```python
# Модель: tts_models/multilingual/multi-dataset/xtts_v2
```

**Переваги:**
- ✅ **Zero-shot voice cloning** - один зразок голосу для всіх мов
- ✅ **22 мови** включно з українською (experimental)
- ✅ **Висока якість** синтезу
- ✅ **Hugging Face інтеграція** через TTS library
- ✅ **Локальне розгортання** без інтернету

**Недоліки:**
- ⚠️ Українська підтримка в experimental статусі
- ⚠️ Потребує 8+ GB VRAM
- ⚠️ Повільна генерація (10-15 сек для 1 хв аудіо)

### 2. **Bark by Suno AI** - ⭐ АЛЬТЕРНАТИВА
```python
# Модель: suno/bark
```

**Переваги:**
- ✅ **Multilingual** з хорошою якістю
- ✅ **Voice consistency** між мовами
- ✅ **Простота використання** через Transformers
- ✅ **Активна спільнота** та документація

**Недоліки:**
- ❌ **Обмежена українська** (потребує fine-tuning)
- ⚠️ Великий розмір моделі (10+ GB)

---

## 🛠️ Технічна імплементація

### Архітектура рішення:

```
[Текст UA+EN] → [Language Detection] → [Voice Cloning] → [TTS Generation] → [Audio Output]
                         ↓
              [Speaker Embedding Cache] ← [Reference Voice Sample]
```

### Код імплементації:

```python
from TTS.api import TTS
import torch
import librosa
import soundfile as sf
from langdetect import detect

class BilingualVideoLessonTTS:
    def __init__(self, reference_voice_path="./reference_voice.wav"):
        """
        Ініціалізація двомовної TTS системи
        
        Args:
            reference_voice_path: Шлях до зразка голосу (5-10 сек)
        """
        # Завантажити XTTS v2 модель
        self.tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")
        self.reference_voice = reference_voice_path
        
        # Підтримувані мови
        self.supported_languages = {
            'uk': 'uk',  # Ukrainian
            'en': 'en',  # English
            'ru': 'ru'   # Russian (fallback for Ukrainian)
        }
        
        print("✅ XTTS v2 модель завантажена")
    
    def detect_language(self, text):
        """Автоматичне визначення мови тексту"""
        try:
            lang = detect(text)
            if lang in self.supported_languages:
                return self.supported_languages[lang]
            else:
                # Fallback до англійської
                return 'en'
        except:
            return 'en'
    
    def synthesize_bilingual_segment(self, text, force_language=None):
        """
        Синтез мови для одного сегменту тексту
        
        Args:
            text: Текст для озвучки
            force_language: Примусова мова (якщо автодетекція не працює)
        
        Returns:
            numpy.array: Аудіо дані
        """
        # Визначити мову
        language = force_language or self.detect_language(text)
        
        print(f"🎭 Синтез: {language} | Текст: {text[:50]}...")
        
        # Генерація з клонуванням голосу
        audio = self.tts.tts(
            text=text,
            speaker_wav=self.reference_voice,
            language=language,
            split_sentences=True  # Покращує якість довгих текстів
        )
        
        return audio
    
    def process_lesson_script(self, script_segments, output_path="lesson_audio.wav"):
        """
        Обробити повний сценарій уроку
        
        Args:
            script_segments: Список сегментів тексту
            output_path: Шлях збереження фінального аудіо
        
        Returns:
            str: Шлях до створеного аудіофайлу
        """
        print(f"🎬 Обробка {len(script_segments)} сегментів...")
        
        all_audio = []
        timestamps = []
        current_time = 0.0
        
        for i, segment in enumerate(script_segments):
            # Синтез сегменту
            audio = self.synthesize_bilingual_segment(
                text=segment['text'],
                force_language=segment.get('language')
            )
            
            # Додати паузу між сегментами (0.5 сек)
            pause = [0.0] * int(0.5 * 22050)  # 22050 Hz sample rate
            
            # Зберегти timestamp
            duration = len(audio) / 22050
            timestamps.append({
                'segment': i,
                'start': current_time,
                'end': current_time + duration,
                'text': segment['text']
            })
            
            all_audio.extend(audio)
            all_audio.extend(pause)
            current_time += duration + 0.5
            
            print(f"  ✅ Сегмент {i+1}/{len(script_segments)} завершено")
        
        # Зберегти фінальне аудіо
        sf.write(output_path, all_audio, 22050)
        
        # Зберегти timestamps для субтитрів
        timestamps_path = output_path.replace('.wav', '_timestamps.json')
        with open(timestamps_path, 'w', encoding='utf-8') as f:
            json.dump(timestamps, f, indent=2, ensure_ascii=False)
        
        print(f"🎯 Аудіо збережено: {output_path}")
        print(f"📋 Timestamps: {timestamps_path}")
        
        return output_path, timestamps_path

# Приклад використання
def create_lesson_audio():
    """Створити аудіо для відеоуроку"""
    
    # Сценарій уроку (мішаний контент)
    lesson_script = [
        {
            'text': 'Привіт! Сьогодні ми вивчаємо машинне навчання.',
            'language': 'uk'
        },
        {
            'text': 'Machine learning is a subset of artificial intelligence.',
            'language': 'en'
        },
        {
            'text': 'Основні типи навчання: навчання з учителем та без учителя.',
            'language': 'uk'
        },
        {
            'text': 'Supervised learning uses labeled data to train models.',
            'language': 'en'
        },
        {
            'text': 'Дякую за увагу! Продовжуємо навчання.',
            'language': 'uk'
        }
    ]
    
    # Ініціалізація TTS системи
    tts_system = BilingualVideoLessonTTS(
        reference_voice_path="./instructor_voice_sample.wav"
    )
    
    # Генерація аудіо
    audio_path, timestamps_path = tts_system.process_lesson_script(lesson_script)
    
    return audio_path, timestamps_path

if __name__ == "__main__":
    create_lesson_audio()
```

---

## ⚙️ Налаштування та вимоги

### Системні вимоги:
```bash
# Hardware
GPU: NVIDIA GTX 1080 Ti / RTX 3060 або краще
RAM: 16 GB+
Storage: 15 GB для моделей

# Software
Python: 3.8+
CUDA: 11.8+
```

### Встановлення:
```bash
# Встановити TTS library
pip install TTS

# Додаткові залежності
pip install langdetect librosa soundfile

# Перевірити GPU підтримку
python -c "import torch; print(torch.cuda.is_available())"

# Завантажити модель (автоматично при першому запуску)
python -c "from TTS.api import TTS; TTS('tts_models/multilingual/multi-dataset/xtts_v2')"
```

---

## 🔧 Оптимізація продуктивності

### 1. **Кешування моделі:**
```python
# Завантажити модель один раз при старті програми
class OptimizedTTS:
    _instance = None
    _model = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._model = TTS("tts_models/multilingual/multi-dataset/xtts_v2")
        return cls._instance
```

### 2. **Batch processing:**
```python
def process_batch_segments(self, segments_batch):
    """Обробити кілька сегментів за раз"""
    audio_outputs = []
    
    for segment in segments_batch:
        audio = self.tts.tts(
            text=segment['text'],
            speaker_wav=self.reference_voice,
            language=segment['language']
        )
        audio_outputs.append(audio)
    
    return audio_outputs
```

### 3. **Прискорення inference:**
```python
# Зменшити якість для швидшого synthesis
self.tts.tts(
    text=text,
    speaker_wav=self.reference_voice,
    language=language,
    speed=1.2,  # Трохи швидше
    temperature=0.7  # Менша варіативність = швидше
)
```

---

## 🎯 Інтеграція з AI Video Lesson Generator

### Pipeline інтеграції:
```
[LLM Script Generation] → [Language Segmentation] → [TTS Processing] → [Video Rendering]
```

### Конфігурація модуля:
```python
# config/tts_config.py
TTS_CONFIG = {
    "model": "xtts_v2",
    "reference_voice": "./assets/instructor_voice.wav",
    "supported_languages": ["uk", "en"],
    "output_format": "wav",
    "sample_rate": 22050,
    "chunk_length": 20,  # максимальна довжина сегменту (секунди)
    "pause_between_segments": 0.5,
    "quality": "high"  # high, medium, fast
}
```

---

## 📊 Оцінка якості

### Метрики:
- **WER (Word Error Rate)**: < 5% для англійської, < 10% для української
- **MOS (Mean Opinion Score)**: > 4.0/5.0 для натуральності голосу
- **Consistency Score**: > 90% схожості голосу між мовами
- **Speed**: < 2x real-time generation

### Тестування:
```python
def evaluate_tts_quality():
    """Оцінити якість TTS системи"""
    test_phrases = [
        ("Привіт, як справи?", "uk"),
        ("Hello, how are you?", "en"),
        ("Машинне навчання - це круто!", "uk"),
        ("Machine learning is awesome!", "en")
    ]
    
    for text, lang in test_phrases:
        audio = tts.synthesize_bilingual_segment(text, lang)
        # Аналіз якості аудіо
        quality_score = analyze_audio_quality(audio)
        print(f"{lang}: {quality_score}")
```

---

## 🚀 Roadmap впровадження

### Тиждень 1: Налаштування
- [x] Встановити TTS environment
- [x] Протестувати XTTS v2 з англійською
- [ ] Протестувати українську підтримку
- [ ] Записати reference voice sample

### Тиждень 2: Розробка
- [ ] Імплементувати BilingualVideoLessonTTS клас
- [ ] Створити language detection pipeline
- [ ] Інтегрувати з існуючою системою

### Тиждень 3: Оптимізація
- [ ] Налаштувати кешування моделей
- [ ] Оптимізувати швидкість inference
- [ ] Створити batch processing

### Тиждень 4: Тестування
- [ ] Комплексне тестування на різних текстах
- [ ] Оцінка якості української мови
- [ ] Фінальна інтеграція в продакшн

---

**📅 Статус:** Готово до імплементації  
**🎯 Очікуваний результат:** Консистентний голос для українського та англійського контенту з якістю 4.0+ MOS
