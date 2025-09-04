"""
Інсталяційний скрипт для AI Video Lesson Generator
==================================================

Автоматичне встановлення всіх залежностей та налаштування системи
Перевірка сумісності та конфігурація середовища
"""

import subprocess
import sys
import platform
import os
from pathlib import Path
import json

def print_header():
    """Показати заголовок інсталятора"""
    print("🚀 AI Video Lesson Generator - Інсталятор")
    print("=" * 50)
    print("Професійна система вирівнювання для відеоуроків")
    print("Базується на WhisperX та Pyannote Audio")
    print("=" * 50)

def check_python_version():
    """Перевірити версію Python"""
    print("🐍 Перевірка версії Python...")
    
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python {version.major}.{version.minor} не підтримується")
        print("✅ Потрібен Python 3.8 або новіший")
        return False
    
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} - підходить")
    return True

def check_system_requirements():
    """Перевірити системні вимоги"""
    print("\n🖥️  Перевірка системних вимог...")
    
    # Перевірити ОС
    os_name = platform.system()
    print(f"💻 Операційна система: {os_name}")
    
    # Перевірити архітектуру
    arch = platform.machine()
    print(f"🔧 Архітектура: {arch}")
    
    # Перевірити пам'ять
    try:
        import psutil
        memory = psutil.virtual_memory()
        memory_gb = memory.total / (1024**3)
        print(f"💾 Оперативна пам'ять: {memory_gb:.1f} GB")
        
        if memory_gb < 4:
            print("⚠️  Рекомендується мінімум 4 GB пам'яті")
        elif memory_gb >= 8:
            print("✅ Достатньо пам'яті для великих моделей")
    except ImportError:
        print("⚠️  psutil не доступно для перевірки пам'яті")
    
    return True

def install_pytorch():
    """Встановити PyTorch"""
    print("\n🔥 Встановлення PyTorch...")
    
    try:
        import torch
        print(f"✅ PyTorch вже встановлено: {torch.__version__}")
        
        # Перевірити CUDA
        if torch.cuda.is_available():
            print(f"🎮 CUDA доступно: {torch.version.cuda}")
            print(f"🎯 GPU: {torch.cuda.get_device_name(0)}")
        else:
            print("💻 Використовуватиметься CPU (CUDA недоступно)")
        
        return True
    except ImportError:
        print("📦 Встановлюємо PyTorch...")
        
        # Визначити команду встановлення
        if platform.system() == "Windows":
            cmd = [
                sys.executable, "-m", "pip", "install", 
                "torch", "torchaudio", "--index-url", 
                "https://download.pytorch.org/whl/cu118"
            ]
        else:
            cmd = [
                sys.executable, "-m", "pip", "install", 
                "torch", "torchaudio"
            ]
        
        try:
            subprocess.run(cmd, check=True)
            print("✅ PyTorch встановлено успішно")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Помилка встановлення PyTorch: {e}")
            return False

def install_whisperx():
    """Встановити WhisperX"""
    print("\n🎙️  Встановлення WhisperX...")
    
    try:
        import whisperx
        print(f"✅ WhisperX вже встановлено")
        return True
    except ImportError:
        print("📦 Встановлюємо WhisperX...")
        
        cmd = [
            sys.executable, "-m", "pip", "install", 
            "git+https://github.com/m-bain/whisperx.git"
        ]
        
        try:
            subprocess.run(cmd, check=True)
            print("✅ WhisperX встановлено успішно")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Помилка встановлення WhisperX: {e}")
            print("⚠️  Спробуйте встановити вручну:")
            print("   pip install git+https://github.com/m-bain/whisperx.git")
            return False

def install_dependencies():
    """Встановити основні залежності"""
    print("\n📦 Встановлення залежностей...")
    
    requirements_file = Path("requirements.txt")
    if not requirements_file.exists():
        print("❌ requirements.txt не знайдено")
        return False
    
    cmd = [sys.executable, "-m", "pip", "install", "-r", str(requirements_file)]
    
    try:
        subprocess.run(cmd, check=True)
        print("✅ Залежності встановлено успішно")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Помилка встановлення залежностей: {e}")
        return False

def install_package():
    """Встановити сам пакет"""
    print("\n🎯 Встановлення AI Video Lesson Generator...")
    
    cmd = [sys.executable, "-m", "pip", "install", "-e", "."]
    
    try:
        subprocess.run(cmd, check=True)
        print("✅ Пакет встановлено успішно")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Помилка встановлення пакету: {e}")
        return False

def setup_directories():
    """Створити необхідні директорії"""
    print("\n📁 Створення директорій...")
    
    directories = [
        "output",
        "temp", 
        "cache",
        "models",
        "logs"
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ {directory}/")
    
    return True

def create_default_config():
    """Створити конфігурацію за замовчуванням"""
    print("\n⚙️  Створення конфігурації...")
    
    config_file = Path("user_config.json")
    
    # Завантажити шаблон конфігурації
    default_config_file = Path("config/default_config.json")
    if default_config_file.exists():
        with open(default_config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)
    else:
        # Базова конфігурація
        config = {
            "whisperx": {
                "model_size": "large-v3",
                "device": "auto",
                "language": "uk"
            },
            "system": {
                "output_dir": "./output",
                "temp_dir": "./temp"
            }
        }
    
    # Автовизначення оптимальних налаштувань
    try:
        import torch
        if torch.cuda.is_available():
            config["whisperx"]["device"] = "cuda"
            config["whisperx"]["compute_type"] = "float16"
        else:
            config["whisperx"]["device"] = "cpu"
            config["whisperx"]["compute_type"] = "int8"
            config["whisperx"]["model_size"] = "medium"  # Менша модель для CPU
    except ImportError:
        pass
    
    # Зберегти конфігурацію
    with open(config_file, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Конфігурація збережена: {config_file}")
    return True

def test_installation():
    """Тестувати встановлення"""
    print("\n🧪 Тестування встановлення...")
    
    try:
        # Тест імпорту
        from forced_alignment import VideoLessonAligner, get_system_info
        print("✅ Модуль імпортується успішно")
        
        # Показати системну інформацію
        info = get_system_info()
        print(f"📊 Версія: {info['version']}")
        print(f"🔧 PyTorch: {info.get('torch_version', 'Недоступно')}")
        print(f"🎮 CUDA: {'Так' if info.get('cuda_available') else 'Ні'}")
        
        if info.get('gpu_name'):
            print(f"🎯 GPU: {info['gpu_name']}")
        
        return True
    except Exception as e:
        print(f"❌ Помилка тестування: {e}")
        return False

def show_next_steps():
    """Показати наступні кроки"""
    print("\n" + "="*50)
    print("🎉 Встановлення завершено!")
    print("="*50)
    
    print("\n📖 Наступні кроки:")
    print("1. Налаштуйте HuggingFace токен (для Pyannote):")
    print("   export HUGGINGFACE_TOKEN=your_token_here")
    
    print("\n2. Протестуйте систему:")
    print("   python examples/usage_examples.py")
    
    print("\n3. Використайте CLI:")
    print("   video-lesson-align --help")
    
    print("\n4. Або використайте Python API:")
    print("   from forced_alignment import align_video_lesson")
    
    print("\n📚 Документація: README.md")
    print("🐛 Проблеми: https://github.com/aivideolesson/ai-video-lesson-generator/issues")
    
    print("\n🚀 Готово до використання!")

def main():
    """Головна функція інсталятора"""
    print_header()
    
    # Перевірки
    if not check_python_version():
        return False
    
    if not check_system_requirements():
        return False
    
    # Встановлення
    steps = [
        ("PyTorch", install_pytorch),
        ("WhisperX", install_whisperx), 
        ("Залежності", install_dependencies),
        ("Пакет", install_package),
        ("Директорії", setup_directories),
        ("Конфігурація", create_default_config),
        ("Тестування", test_installation)
    ]
    
    for step_name, step_func in steps:
        if not step_func():
            print(f"\n❌ Помилка на кроці: {step_name}")
            print("🔧 Спробуйте встановити залежності вручну")
            return False
    
    show_next_steps()
    return True

if __name__ == "__main__":
    success = main()
    
    if not success:
        print("\n💡 Поради по усуненню проблем:")
        print("- Перевірте інтернет з'єднання")
        print("- Оновіть pip: python -m pip install --upgrade pip")
        print("- Встановіть Git для роботи з репозиторіями")
        print("- Переконайтеся, що у вас права адміністратора")
        
        sys.exit(1)
    else:
        print("\n✨ Успіх! AI Video Lesson Generator готовий до роботи!")
        sys.exit(0)
