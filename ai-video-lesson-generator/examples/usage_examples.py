"""
Приклад використання AI Video Lesson Generator
==============================================

Демонстрація основних можливостей системи вирівнювання
Включає базове та продвинуте використання
"""

import asyncio
import logging
import sys
from pathlib import Path

# Додати батьківську директорію до шляху Python
sys.path.insert(0, str(Path(__file__).parent.parent))

# Імпорт компонентів системи
from forced_alignment import VideoLessonAligner, align_video_lesson
from forced_alignment.config_manager import ConfigManager

# Налаштування логування
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def example_basic_usage():
    """Приклад базового використання"""
    print("\n" + "="*60)
    print("🎯 ПРИКЛАД 1: Базове використання")
    print("="*60)
    
    # Примітка: замініть на реальний шлях до вашого аудіо/відео файлу
    audio_file = "example_audio.wav"  # Ваш файл тут
    
    if not Path(audio_file).exists():
        print(f"⚠️  Файл {audio_file} не знайдено. Створіть тестовий файл або змініть шлях.")
        return
    
    try:
        # Простий виклик функції
        result = await align_video_lesson(
            audio_path=audio_file,
            output_dir="./output/basic_example",
            language="uk",  # Українська мова
            include_speakers=True,
            subtitle_formats=["srt", "vtt"]
        )
        
        # Показати результати
        print(f"✅ Транскрипція завершена!")
        print(f"📝 Текст: {result.transcription[:100]}...")
        print(f"🎬 Сегментів: {len(result.segments)}")
        print(f"🎤 Спікери: {result.speakers or 'Не виявлено'}")
        print(f"⏱️  Час обробки: {result.processing_time:.2f} сек")
        
    except Exception as e:
        print(f"❌ Помилка: {e}")


async def example_advanced_configuration():
    """Приклад продвинутого налаштування"""
    print("\n" + "="*60)
    print("🔧 ПРИКЛАД 2: Продвинуте налаштування")
    print("="*60)
    
    # Створити та налаштувати конфігурацію
    config = ConfigManager()
    
    # Налаштування WhisperX
    config.whisperx_config.model_size = "large-v3"
    config.whisperx_config.language = "uk"
    config.whisperx_config.batch_size = 16
    config.whisperx_config.device = "auto"  # автовизначення cuda/cpu
    
    # Налаштування субтитрів
    config.subtitle_config.max_line_length = 50
    config.subtitle_config.min_segment_duration = 1.0
    config.subtitle_config.advanced_splitting = True
    
    # Налаштування аудіо
    config.audio_config.sample_rate = 16000
    config.audio_config.normalize = True
    
    # Зберегти конфігурацію
    config.save_config("./output/example_config.json")
    print("💾 Конфігурацію збережено в example_config.json")
    
    # Показати системну інформацію
    print(f"🖥️  Система: {config}")
    
    # Створити aligner з налаштуваннями
    aligner = VideoLessonAligner(
        config_file="./output/example_config.json",
        language="uk"
    )
    
    print("🎯 Aligner ініціалізовано з налаштуваннями")


async def example_batch_processing():
    """Приклад пакетної обробки"""
    print("\n" + "="*60)
    print("📦 ПРИКЛАД 3: Пакетна обробка")
    print("="*60)
    
    # Створити тестову структуру (якщо файлів немає)
    test_dir = Path("./test_videos")
    test_dir.mkdir(exist_ok=True)
    
    # Знайти аудіо/відео файли
    extensions = [".wav", ".mp3", ".mp4", ".m4a"]
    audio_files = []
    
    for ext in extensions:
        audio_files.extend(test_dir.glob(f"*{ext}"))
    
    if not audio_files:
        print(f"⚠️  Файли не знайдено в {test_dir}")
        print(f"📁 Додайте файли в директорію {test_dir} для тестування")
        return
    
    print(f"📂 Знайдено {len(audio_files)} файлів для обробки")
    
    # Ініціалізувати aligner
    aligner = VideoLessonAligner(language="uk")
    
    try:
        await aligner.initialize()
        
        # Пакетна обробка
        results = await aligner.batch_align(
            audio_files=audio_files,
            output_dir="./output/batch_results",
            subtitle_formats=["srt", "vtt"],
            include_speakers=True
        )
        
        # Аналіз результатів
        successful = 0
        failed = 0
        
        for i, result in enumerate(results):
            if result.metadata and 'error' in result.metadata:
                print(f"❌ {audio_files[i].name}: {result.metadata['error']}")
                failed += 1
            else:
                print(f"✅ {audio_files[i].name}: {len(result.segments)} сегментів")
                successful += 1
        
        print(f"\n📊 Результати пакетної обробки:")
        print(f"✅ Успішно: {successful}")
        print(f"❌ Помилки: {failed}")
        
    except Exception as e:
        print(f"❌ Помилка пакетної обробки: {e}")
    finally:
        await aligner.cleanup()


async def example_custom_subtitle_processing():
    """Приклад налаштування обробки субтитрів"""
    print("\n" + "="*60)
    print("📝 ПРИКЛАД 4: Налаштування субтитрів")
    print("="*60)
    
    from forced_alignment.whisperx_integration.subtitle_processor import SubtitleProcessor, SubtitleSegment
    
    # Створити процесор субтитрів
    processor = SubtitleProcessor(
        language="uk",
        max_line_length=40,  # Коротші рядки
        min_segment_duration=1.5,  # Довші сегменти
        max_segment_duration=5.0
    )
    
    # Створити тестові сегменти
    test_segments = [
        SubtitleSegment(
            start=0.0,
            end=3.5,
            text="Привіт! Це перший тестовий сегмент для демонстрації роботи системи.",
            speaker="Speaker_1"
        ),
        SubtitleSegment(
            start=4.0,
            end=7.2,
            text="А це другий сегмент з іншим спікером та довшим текстом для тестування.",
            speaker="Speaker_2"
        ),
        SubtitleSegment(
            start=8.0,
            end=11.0,
            text="Третій сегмент завершує наш приклад демонстрації.",
            speaker="Speaker_1"
        )
    ]
    
    # Створити директорію для виводу
    output_dir = Path("./output/subtitle_examples")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Генерувати різні формати
    formats = ["srt", "vtt"]
    
    for format_type in formats:
        success = processor.save_subtitles(
            segments=test_segments,
            output_path=output_dir / f"example.{format_type}",
            format_type=format_type,
            include_speaker_labels=True
        )
        
        if success:
            print(f"✅ Створено {format_type.upper()}: {output_dir / f'example.{format_type}'}")
        else:
            print(f"❌ Помилка створення {format_type.upper()}")
    
    # Показати зміст SRT файлу
    srt_file = output_dir / "example.srt"
    if srt_file.exists():
        print(f"\n📄 Зміст SRT файлу:")
        print("-" * 40)
        with open(srt_file, 'r', encoding='utf-8') as f:
            print(f.read())


async def example_system_info():
    """Приклад отримання системної інформації"""
    print("\n" + "="*60)
    print("🖥️  ПРИКЛАД 5: Системна інформація")
    print("="*60)
    
    try:
        # Створити aligner
        aligner = VideoLessonAligner()
        await aligner.initialize()
        
        # Отримати системну інформацію
        sys_info = aligner.get_system_info()
        supported_formats = aligner.get_supported_formats()
        
        print("🔧 Конфігурація системи:")
        print(f"  Backend: {sys_info['backend']}")
        print(f"  Device: {sys_info['device']}")
        print(f"  WhisperX Model: {sys_info['whisperx_model']}")
        print(f"  Language: {sys_info['language']}")
        
        print("\n💾 Пам'ять:")
        memory = sys_info['memory_info']
        if 'error' not in memory:
            print(f"  Загальна: {memory['total_gb']:.1f} GB")
            print(f"  Доступна: {memory['available_gb']:.1f} GB")
            print(f"  Використано: {memory['percent_used']:.1f}%")
        else:
            print(f"  {memory['error']}")
        
        print("\n📁 Підтримувані формати:")
        for category, formats in supported_formats.items():
            category_name = category.replace('_', ' ').title()
            print(f"  {category_name}: {', '.join(formats)}")
        
        await aligner.cleanup()
        
    except Exception as e:
        print(f"❌ Помилка отримання системної інформації: {e}")


async def run_all_examples():
    """Запустити всі приклади"""
    print("🚀 AI Video Lesson Generator - Приклади використання")
    print("=" * 60)
    
    try:
        await example_basic_usage()
        await example_advanced_configuration()
        await example_batch_processing()
        await example_custom_subtitle_processing()
        await example_system_info()
        
        print("\n" + "="*60)
        print("🎉 Всі приклади завершено!")
        print("="*60)
        print("📁 Результати збережено в ./output/")
        print("📖 Дивіться README.md для детальної документації")
        print("🤝 Приєднуйтесь до розробки на GitHub!")
        
    except KeyboardInterrupt:
        print("\n⏹️  Виконання перервано користувачем")
    except Exception as e:
        print(f"\n❌ Загальна помилка: {e}")


if __name__ == "__main__":
    # Створити директорію для виводу
    Path("./output").mkdir(exist_ok=True)
    
    # Запустити приклади
    asyncio.run(run_all_examples())
