# AI Video Lesson Generator - Forced Alignment System

Професійна система вирівнювання аудіо та відео для генерації субтитрів відеоуроків на основі технологій WhisperX та Pyannote Audio.

## 🎯 Основні можливості

- **Автоматична транскрипція** з використанням WhisperX (70x швидше за реальний час)
- **Діаризація спікерів** з Pyannote Audio для розпізнавання різних мовців
- **Інтелектуальне розбиття тексту** з лінгвістичними правилами
- **Підтримка багатьох форматів** субтитрів (SRT, VTT, ASS)
- **Пакетна обробка** множини файлів
- **Професійний CLI** інтерфейс
- **Гнучка конфігурація** з підтримкою JSON/YAML

## 🚀 Швидкий старт

### Встановлення

```bash
# Клонувати репозиторій
git clone https://github.com/aivideolesson/ai-video-lesson-generator.git
cd ai-video-lesson-generator

# Встановити залежності
pip install -r requirements.txt

# Або встановити пакет
pip install -e .
```

### Базове використання

```python
import asyncio
from forced_alignment import align_video_lesson

async def main():
    result = await align_video_lesson(
        audio_path="path/to/video.mp4",
        output_dir="./output",
        language="uk",  # Українська мова
        include_speakers=True,
        subtitle_formats=["srt", "vtt"]
    )
    
    print(f"Транскрипція: {result.transcription}")
    print(f"Сегменти: {len(result.segments)}")
    print(f"Спікери: {result.speakers}")

# Запуск
asyncio.run(main())
```

### CLI використання

```bash
# Базове вирівнювання
video-lesson-align align video.mp4 --language uk --speakers --formats srt vtt

# Пакетна обробка
video-lesson-align batch ./videos --output ./results --speakers

# Показати інформацію про систему
video-lesson-align info

# Тестування на короткому сегменті
video-lesson-align test audio.wav --duration 60
```

## 📋 Підтримувані формати

### Вхідні формати
- **Аудіо**: WAV, MP3, M4A, FLAC, OGG
- **Відео**: MP4, AVI, MOV, MKV, WEBM

### Вихідні формати
- **Субтитри**: SRT, VTT, ASS
- **Транскрипція**: TXT, JSON

## 🔧 Конфігурація

### Приклад config.json

```json
{
  "whisperx": {
    "model_size": "large-v3",
    "device": "cuda",
    "batch_size": 16,
    "language": "uk",
    "compute_type": "float16"
  },
  "pyannote": {
    "device": "cuda",
    "use_auth_token": "your_huggingface_token"
  },
  "subtitle": {
    "max_line_length": 45,
    "min_segment_duration": 0.5,
    "max_segment_duration": 6.0,
    "advanced_splitting": true
  },
  "system": {
    "output_dir": "./output",
    "temp_dir": "./temp",
    "log_level": "INFO"
  }
}
```

### Змінні середовища

```bash
# WhisperX налаштування
export FORCED_ALIGN_WHISPERX_MODEL=large-v3
export FORCED_ALIGN_WHISPERX_DEVICE=cuda
export FORCED_ALIGN_WHISPERX_LANGUAGE=uk

# Pyannote токен
export HUGGINGFACE_TOKEN=your_token_here

# Системні налаштування
export FORCED_ALIGN_OUTPUT_DIR=./results
export FORCED_ALIGN_LOG_LEVEL=DEBUG
```

## 🧩 Архітектура компонентів

```
forced_alignment/
├── config_manager.py      # Управління конфігурацією
├── aligner.py            # Головний клас інтеграції
├── cli.py               # Інтерфейс командного рядка
└── whisperx_integration/
    ├── whisperx_aligner.py    # WhisperX обгортка
    ├── audio_processor.py     # Обробка аудіо
    └── subtitle_processor.py  # Генерація субтитрів
```

## 💡 Приклади використання

### Детальне налаштування

```python
from forced_alignment import VideoLessonAligner
from forced_alignment.config_manager import ConfigManager

# Створити конфігурацію
config = ConfigManager()
config.whisperx_config.model_size = "large-v3"
config.whisperx_config.language = "uk"
config.pyannote_config.use_auth_token = "your_token"

# Ініціалізувати aligner
aligner = VideoLessonAligner(language="uk")
await aligner.initialize()

# Обробити файл
result = await aligner.align_audio(
    audio_path="lesson.mp4",
    output_dir="./subtitles",
    subtitle_formats=["srt", "vtt"],
    include_speakers=True,
    advanced_splitting=True
)

# Зберегти конфігурацію
config.save_config("my_config.json")
```

### Пакетна обробка з налаштуваннями

```python
import asyncio
from pathlib import Path
from forced_alignment import VideoLessonAligner

async def process_course_videos():
    aligner = VideoLessonAligner(
        config_file="course_config.json",
        language="uk"
    )
    
    # Знайти всі відео файли
    video_files = list(Path("./course_videos").glob("*.mp4"))
    
    # Обробити пакетно
    results = await aligner.batch_align(
        audio_files=video_files,
        output_dir="./course_subtitles",
        subtitle_formats=["srt", "vtt"],
        include_speakers=True
    )
    
    # Аналіз результатів
    for i, result in enumerate(results):
        if result.metadata and 'error' in result.metadata:
            print(f"Помилка у файлі {video_files[i]}: {result.metadata['error']}")
        else:
            print(f"Успішно: {video_files[i]} - {len(result.segments)} сегментів")

asyncio.run(process_course_videos())
```

## 🔍 Усунення проблем

### Поширені помилки

1. **Модуль whisperx не знайдено**
   ```bash
   pip install git+https://github.com/m-bain/whisperx.git
   ```

2. **CUDA не доступна**
   ```python
   # Використати CPU
   config.whisperx_config.device = "cpu"
   config.pyannote_config.device = "cpu"
   ```

3. **Недостатньо пам'яті**
   ```python
   # Зменшити розмір пакету
   config.whisperx_config.batch_size = 8
   config.whisperx_config.model_size = "medium"
   ```

### Логування

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📊 Продуктивність

### Бенчмарки (на NVIDIA RTX 4090)

| Модель | Швидкість | Точність | Пам'ять |
|---------|-----------|----------|---------|
| tiny | 100x RT | 85% | 1GB |
| base | 80x RT | 90% | 1.5GB |
| small | 70x RT | 92% | 2GB |
| medium | 60x RT | 94% | 4GB |
| large-v3 | 50x RT | 96% | 8GB |

*RT = Real Time (реальний час)*

## 🛡️ Ліцензії

- **WhisperX**: BSD 2-Clause License
- **Pyannote**: MIT License  
- **Цей проект**: MIT License

## 🤝 Внесок у розробку

1. Fork репозиторій
2. Створіть feature гілку (`git checkout -b feature/amazing-feature`)
3. Commit зміни (`git commit -m 'Add amazing feature'`)
4. Push до гілки (`git push origin feature/amazing-feature`)
5. Відкрийте Pull Request

## 📞 Підтримка

- **Issues**: [GitHub Issues](https://github.com/aivideolesson/ai-video-lesson-generator/issues)
- **Документація**: [ReadTheDocs](https://aivideolesson.readthedocs.io/)
- **Email**: team@aivideolesson.ai

## 🏆 Подяки

- [WhisperX](https://github.com/m-bain/whisperx) - Швидка транскрипція та вирівнювання
- [Pyannote Audio](https://github.com/pyannote/pyannote-audio) - Діаризація спікерів
- [OpenAI Whisper](https://github.com/openai/whisper) - Базова модель розпізнавання мови

---

<div align="center">
  <p><strong>AI Video Lesson Generator</strong> - Професійні субтитри для освітніх відео</p>
  <p>Зроблено з ❤️ для української освіти</p>
</div>
