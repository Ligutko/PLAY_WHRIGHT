"""
ДЕМО: Двомовна озвучка для AI Video Lesson Generator
==================================================

Практичний приклад роботи з XTTS v2 для української та англійської мови
"""

import os
import json
import numpy as np
from pathlib import Path

# Перевірка доступності бібліотек
try:
    from TTS.api import TTS
    tts_available = True
except ImportError:
    tts_available = False
    print("⚠️ TTS library не встановлена. Запустіть: pip install TTS")

try:
    from langdetect import detect
    langdetect_available = True
except ImportError:
    langdetect_available = False
    print("⚠️ langdetect не встановлена. Запустіть: pip install langdetect")

try:
    import soundfile as sf
    soundfile_available = True
except ImportError:
    soundfile_available = False
    print("⚠️ soundfile не встановлена. Запустіть: pip install soundfile")

class BilingualTTSDemo:
    """Демонстрація двомовної TTS системи"""
    
    def __init__(self):
        self.demo_ready = tts_available and langdetect_available and soundfile_available
        self.model_info = {
            "recommended_model": "tts_models/multilingual/multi-dataset/xtts_v2",
            "alternative_models": [
                "tts_models/multilingual/multi-dataset/bark",
                "tts_models/en/ljspeech/tacotron2-DDC",
                "tts_models/uk/mai/glow-tts"
            ]
        }
    
    def check_system_requirements(self):
        """Перевірити системні вимоги"""
        
        print("🔍 ПЕРЕВІРКА СИСТЕМНИХ ВИМОГ")
        print("="*50)
        
        # Python версія
        import sys
        python_version = sys.version
        print(f"🐍 Python: {python_version.split()[0]}")
        
        # GPU доступність
        try:
            import torch
            gpu_available = torch.cuda.is_available()
            if gpu_available:
                gpu_name = torch.cuda.get_device_name(0)
                gpu_memory = torch.cuda.get_device_properties(0).total_memory / 1024**3
                print(f"🎮 GPU: {gpu_name} ({gpu_memory:.1f} GB)")
            else:
                print("⚠️ GPU: Не доступний (буде використовуватися CPU)")
        except ImportError:
            print("❌ PyTorch не встановлений")
        
        # Дисковий простір
        total, used, free = os.statvfs('.').f_frsize * np.array([
            os.statvfs('.').f_blocks,
            os.statvfs('.').f_blocks - os.statvfs('.').f_bavail,
            os.statvfs('.').f_bavail
        ]) if hasattr(os, 'statvfs') else [0, 0, 20*1024**3]  # Fallback для Windows
        
        print(f"💾 Вільний простір: {free/(1024**3):.1f} GB")
        
        # Бібліотеки
        libraries = {
            "TTS": tts_available,
            "langdetect": langdetect_available, 
            "soundfile": soundfile_available
        }
        
        print("\n📚 Бібліотеки:")
        for lib, available in libraries.items():
            status = "✅" if available else "❌"
            print(f"  {status} {lib}")
        
        return all(libraries.values())
    
    def create_installation_script(self):
        """Створити скрипт встановлення"""
        
        script = '''#!/bin/bash
# Скрипт встановлення для двомовної TTS системи

echo "🚀 Встановлення двомовної TTS системи..."

# Оновити pip
pip install --upgrade pip

# Основні залежності
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# TTS library
pip install TTS

# Додаткові бібліотеки
pip install langdetect librosa soundfile numpy

# Перевірити встановлення
python -c "from TTS.api import TTS; print('✅ TTS успішно встановлена')"
python -c "import torch; print(f'✅ GPU доступність: {torch.cuda.is_available()}')"

echo "🎯 Встановлення завершено!"
'''
        
        with open('install_bilingual_tts.sh', 'w', encoding='utf-8') as f:
            f.write(script)
        
        # Windows версія
        windows_script = '''@echo off
REM Скрипт встановлення для Windows

echo 🚀 Встановлення двомовної TTS системи...

REM Оновити pip
pip install --upgrade pip

REM Основні залежності
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

REM TTS library
pip install TTS

REM Додаткові бібліотеки
pip install langdetect librosa soundfile numpy

REM Перевірити встановлення
python -c "from TTS.api import TTS; print('✅ TTS успішно встановлена')"
python -c "import torch; print(f'✅ GPU доступність: {torch.cuda.is_available()}')"

echo 🎯 Встановлення завершено!
pause
'''
        
        with open('install_bilingual_tts.bat', 'w', encoding='utf-8') as f:
            f.write(windows_script)
        
        print("📄 Скрипти встановлення створено:")
        print("  • install_bilingual_tts.sh (Linux/Mac)")
        print("  • install_bilingual_tts.bat (Windows)")
    
    def create_demo_script(self):
        """Створити демонстраційний скрипт"""
        
        demo_code = '''"""
Демонстрація двомовної TTS для AI Video Lesson Generator
========================================================
"""

from TTS.api import TTS
import soundfile as sf
from langdetect import detect
import json

class VideoLessonTTS:
    def __init__(self):
        print("🔄 Завантаження XTTS v2 моделі...")
        self.tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")
        print("✅ Модель завантажена!")
        
        # Створити тестовий reference voice (якщо немає)
        if not os.path.exists("reference_voice.wav"):
            self.create_reference_voice()
    
    def create_reference_voice(self):
        """Створити тестовий reference voice"""
        print("🎤 Створення тестового reference voice...")
        
        # Генерація короткого зразка англійською
        test_audio = self.tts.tts(
            text="Hello, this is a reference voice sample for cloning.",
            language="en"
        )
        
        sf.write("reference_voice.wav", test_audio, 22050)
        print("✅ Reference voice створено: reference_voice.wav")
    
    def synthesize_bilingual_lesson(self):
        """Демонстрація двомовного уроку"""
        
        # Тестовий сценарій
        lesson_segments = [
            ("Привіт! Сьогодні ми вивчаємо штучний інтелект.", "uk"),
            ("Artificial Intelligence is the simulation of human intelligence.", "en"),
            ("Машинне навчання - це підмножина штучного інтелекту.", "uk"),
            ("Deep learning uses neural networks with multiple layers.", "en"),
            ("Дякую за увагу! До зустрічі на наступному уроці.", "uk")
        ]
        
        print(f"🎬 Генерація {len(lesson_segments)} сегментів...")
        
        all_audio = []
        timestamps = []
        current_time = 0.0
        
        for i, (text, language) in enumerate(lesson_segments):
            print(f"  🎭 Сегмент {i+1}: {language} | {text[:30]}...")
            
            # Генерація аудіо з voice cloning
            audio = self.tts.tts(
                text=text,
                speaker_wav="reference_voice.wav",
                language=language
            )
            
            # Додати паузу
            pause = [0.0] * int(0.8 * 22050)
            
            # Timestamps для субтитрів
            duration = len(audio) / 22050
            timestamps.append({
                "start": current_time,
                "end": current_time + duration,
                "text": text,
                "language": language
            })
            
            all_audio.extend(audio)
            all_audio.extend(pause)
            current_time += duration + 0.8
            
            print(f"    ✅ Завершено ({duration:.1f}s)")
        
        # Зберегти результати
        output_path = "bilingual_lesson_demo.wav"
        sf.write(output_path, all_audio, 22050)
        
        # Зберегти timestamps
        with open("bilingual_lesson_timestamps.json", "w", encoding="utf-8") as f:
            json.dump(timestamps, f, indent=2, ensure_ascii=False)
        
        print(f"🎯 Демо завершено!")
        print(f"   Аудіо: {output_path}")
        print(f"   Timestamps: bilingual_lesson_timestamps.json")
        print(f"   Загальна тривалість: {current_time:.1f} секунд")
        
        return output_path

def main():
    """Запустити демонстрацію"""
    
    print("🎭 ДЕМОНСТРАЦІЯ ДВОМОВНОЇ TTS СИСТЕМИ")
    print("="*60)
    
    try:
        # Ініціалізація
        tts_demo = VideoLessonTTS()
        
        # Генерація демо уроку
        output_file = tts_demo.synthesize_bilingual_lesson()
        
        print(f"\\n🎉 Успіх! Відтворіть файл: {output_file}")
        
    except Exception as e:
        print(f"❌ Помилка: {e}")
        print("💡 Переконайтеся що TTS library встановлена: pip install TTS")

if __name__ == "__main__":
    main()
'''
        
        with open('bilingual_tts_demo.py', 'w', encoding='utf-8') as f:
            f.write(demo_code)
        
        print("🎭 Демо-скрипт створено: bilingual_tts_demo.py")
    
    def create_config_template(self):
        """Створити шаблон конфігурації"""
        
        config = {
            "tts_settings": {
                "model": "tts_models/multilingual/multi-dataset/xtts_v2",
                "alternative_models": [
                    "tts_models/multilingual/multi-dataset/bark"
                ],
                "reference_voice_path": "./assets/instructor_voice.wav",
                "output_sample_rate": 22050,
                "chunk_max_length": 250,
                "language_detection": True,
                "voice_cloning": True
            },
            
            "language_settings": {
                "supported_languages": ["uk", "en", "ru"],
                "default_language": "en",
                "fallback_mapping": {
                    "uk": "ru",  # Ukrainian -> Russian fallback
                    "unknown": "en"
                }
            },
            
            "performance_settings": {
                "use_gpu": True,
                "batch_size": 1,
                "cache_models": True,
                "parallel_processing": False,
                "speed_optimization": "balanced"  # fast, balanced, quality
            },
            
            "output_settings": {
                "audio_format": "wav",
                "pause_between_segments": 0.5,
                "normalize_audio": True,
                "create_timestamps": True,
                "create_subtitles": True
            },
            
            "lesson_templates": {
                "intro": {
                    "uk": "Привіт! Сьогодні ми вивчаємо {topic}.",
                    "en": "Hello! Today we are studying {topic}."
                },
                "transition": {
                    "uk": "Тепер розглянемо {next_topic}.",
                    "en": "Now let's look at {next_topic}."
                },
                "conclusion": {
                    "uk": "Дякую за увагу! До зустрічі!",
                    "en": "Thank you for your attention! See you next time!"
                }
            }
        }
        
        with open('bilingual_tts_config.json', 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        
        print("⚙️ Конфігурація створена: bilingual_tts_config.json")
    
    def generate_requirements_txt(self):
        """Створити requirements.txt"""
        
        requirements = """# Двомовна TTS система для AI Video Lesson Generator
# Встановлення: pip install -r requirements.txt

# Основні залежності
torch>=2.0.0
torchaudio>=2.0.0
TTS>=0.20.0

# Обробка аудіо
librosa>=0.10.0
soundfile>=0.12.0
numpy>=1.21.0

# Визначення мови
langdetect>=1.0.9

# Додаткові утиліти
pydub>=0.25.0
scipy>=1.9.0
matplotlib>=3.5.0

# Веб інтерфейс (опціонально)
gradio>=3.0.0
streamlit>=1.25.0

# GPU підтримка (опціонально)
# Розкоментуйте для CUDA підтримки:
# torch-audio-cuda118
# torchaudio-cuda118
"""
        
        with open('requirements.txt', 'w', encoding='utf-8') as f:
            f.write(requirements)
        
        print("📋 Requirements створено: requirements.txt")

def main():
    """Головна функція демо"""
    
    print("🎯 ДЕМОНСТРАЦІЯ ДВОМОВНОЇ TTS СИСТЕМИ")
    print("="*80)
    print("Аналіз компонента для AI Video Lesson Generator")
    print("Фокус: Українська + Англійська, одним голосом")
    print()
    
    demo = BilingualTTSDemo()
    
    # Перевірка системи
    requirements_ok = demo.check_system_requirements()
    
    print(f"\n🛠️ СТВОРЕННЯ ДОПОМІЖНИХ ФАЙЛІВ")
    print("="*50)
    
    # Створити файли
    demo.create_installation_script()
    demo.create_demo_script() 
    demo.create_config_template()
    demo.generate_requirements_txt()
    
    print(f"\n🎯 ПІДСУМОК АНАЛІЗУ:")
    print("="*30)
    print(f"✅ Системні вимоги: {'Виконані' if requirements_ok else 'Потребують встановлення'}")
    print(f"🎭 Рекомендована модель: XTTS v2")
    print(f"🌍 Підтримувані мови: Українська, Англійська")
    print(f"🎤 Voice cloning: Так (один голос для обох мов)")
    print(f"💾 Вимоги GPU: 8+ GB VRAM")
    print(f"⚡ Швидкість: ~2x real-time")
    
    print(f"\n📁 Створені файли:")
    print("  • bilingual_tts_demo.py - Демонстрація роботи")
    print("  • bilingual_tts_config.json - Конфігурація системи")
    print("  • requirements.txt - Залежності Python")
    print("  • install_bilingual_tts.bat/.sh - Скрипти встановлення")
    
    if requirements_ok:
        print(f"\n🚀 Готово до тестування! Запустіть:")
        print("  python bilingual_tts_demo.py")
    else:
        print(f"\n⚠️ Спочатку встановіть залежності:")
        print("  pip install -r requirements.txt")

if __name__ == "__main__":
    main()
