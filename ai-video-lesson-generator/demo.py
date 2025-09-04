"""
Швидкий запуск AI Video Lesson Generator
========================================

Простий скрипт для демонстрації основних можливостей
Підходить для першого знайомства з системою
"""

import asyncio
import sys
from pathlib import Path

# Додати поточну директорію до шляху Python
sys.path.insert(0, str(Path(__file__).parent))

async def main():
    """Головна демо-функція"""
    print("🎬 AI Video Lesson Generator - Демонстрація")
    print("=" * 50)
    
    try:
        # Імпорт головних компонентів
        from forced_alignment import VideoLessonAligner, get_system_info
        from forced_alignment.config_manager import ConfigManager
        
        print("✅ Модулі імпортовано успішно")
        
        # Показати системну інформацію
        print("\n🖥️  Системна інформація:")
        sys_info = get_system_info()
        for key, value in sys_info.items():
            print(f"  {key}: {value}")
        
        # Створити та показати конфігурацію
        print("\n⚙️  Конфігурація за замовчуванням:")
        config = ConfigManager()
        print(f"  Модель WhisperX: {config.whisperx_config.model_size}")
        print(f"  Пристрій: {config.get_device()}")
        print(f"  Мова: {config.whisperx_config.language or 'автовизначення'}")
        print(f"  Директорія виводу: {config.system_config.output_dir}")
        
        # Показати підтримувані формати
        print("\n📁 Підтримувані формати:")
        aligner = VideoLessonAligner()
        formats = aligner.get_supported_formats()
        
        for category, format_list in formats.items():
            category_name = category.replace('_', ' ').title()
            print(f"  {category_name}: {', '.join(format_list)}")
        
        # Демонстрація обробки субтитрів
        print("\n📝 Демонстрація генерації субтитрів:")
        from forced_alignment.whisperx_integration.subtitle_processor import SubtitleProcessor, SubtitleSegment
        
        processor = SubtitleProcessor(language="uk")
        
        # Створити тестові сегменти
        test_segments = [
            SubtitleSegment(
                start=0.0,
                end=3.5,
                text="Привіт! Це демонстрація системи вирівнювання для відеоуроків.",
                speaker="Викладач"
            ),
            SubtitleSegment(
                start=4.0,
                end=7.8,
                text="Система автоматично створює субтитри з підтримкою різних мов.",
                speaker="Викладач"
            ),
            SubtitleSegment(
                start=8.5,
                end=11.2,
                text="Розпізнавання спікерів дозволяє створювати якісні субтитри.",
                speaker="Викладач"
            )
        ]
        
        # Генерувати SRT
        srt_content = processor.generate_srt(test_segments, include_speaker_labels=True)
        
        print("\n📄 Приклад SRT субтитрів:")
        print("-" * 30)
        print(srt_content[:300] + "..." if len(srt_content) > 300 else srt_content)
        
        # Зберегти демо файл
        demo_dir = Path("demo_output")
        demo_dir.mkdir(exist_ok=True)
        
        demo_file = demo_dir / "demo_subtitles.srt"
        with open(demo_file, 'w', encoding='utf-8') as f:
            f.write(srt_content)
        
        print(f"\n💾 Демо субтитри збережено: {demo_file}")
        
        print("\n" + "="*50)
        print("🎉 Демонстрація завершена успішно!")
        print("="*50)
        
        print("\n📖 Для використання системи:")
        print("1. Підготуйте аудіо або відео файл")
        print("2. Запустіть: python examples/usage_examples.py")
        print("3. Або використайте CLI: video-lesson-align align your_file.mp4")
        
        print("\n🚀 Система готова для обробки ваших відеоуроків!")
        
    except ImportError as e:
        print(f"❌ Помилка імпорту: {e}")
        print("\n🔧 Рішення:")
        print("1. Встановіть залежності: pip install -r requirements.txt")
        print("2. Запустіть інсталятор: python install.py")
        print("3. Перевірте Python версію (потрібен 3.8+)")
        
    except Exception as e:
        print(f"❌ Несподівана помилка: {e}")
        print("\n📞 Зверніться за підтримкою:")
        print("- GitHub Issues: https://github.com/aivideolesson/ai-video-lesson-generator/issues")
        print("- Email: team@aivideolesson.ai")

if __name__ == "__main__":
    asyncio.run(main())
