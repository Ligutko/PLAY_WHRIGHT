"""
AI Video Lesson Generator - Forced Alignment System
===================================================

Професійна система вирівнювання аудіо та відео для генерації субтитрів
Базується на WhisperX та Pyannote Audio технологіях

Основні компоненти:
- VideoLessonAligner: Головний клас для вирівнювання
- ConfigManager: Управління конфігурацією
- SubtitleProcessor: Обробка та генерація субтитрів
- AudioProcessor: Обробка аудіо файлів

Приклад використання:
    import asyncio
    from forced_alignment import align_video_lesson
    
    async def main():
        result = await align_video_lesson(
            audio_path="video.mp4",
            language="uk",
            include_speakers=True
        )
        print(f"Створено {len(result.segments)} сегментів")
    
    asyncio.run(main())
"""

__version__ = "1.0.0"
__author__ = "AI Video Lesson Team"
__email__ = "team@aivideolesson.ai"

# Основні імпорти для зручності
from .aligner import VideoLessonAligner, align_video_lesson, AlignmentResult
from .config_manager import ConfigManager, AlignmentBackend, ModelSize

# Компоненти обробки
from .whisperx_integration.whisperx_aligner import WhisperXAligner
from .whisperx_integration.audio_processor import AudioProcessor
from .whisperx_integration.subtitle_processor import SubtitleProcessor, SubtitleSegment

__all__ = [
    # Головні класи
    "VideoLessonAligner",
    "align_video_lesson",
    "AlignmentResult",
    
    # Конфігурація
    "ConfigManager", 
    "AlignmentBackend",
    "ModelSize",
    
    # Компоненти обробки
    "WhisperXAligner",
    "AudioProcessor", 
    "SubtitleProcessor",
    "SubtitleSegment",
    
    # Метадані
    "__version__",
    "__author__",
    "__email__"
]

# Перевірка залежностей при імпорті
def check_dependencies():
    """Перевірити наявність основних залежностей"""
    missing_deps = []
    
    try:
        import torch
    except ImportError:
        missing_deps.append("torch")
    
    try:
        import torchaudio
    except ImportError:
        missing_deps.append("torchaudio")
    
    try:
        import transformers
    except ImportError:
        missing_deps.append("transformers")
    
    if missing_deps:
        import warnings
        warnings.warn(
            f"Відсутні залежності: {', '.join(missing_deps)}. "
            f"Встановіть за допомогою: pip install {' '.join(missing_deps)}",
            ImportWarning
        )
    
    return len(missing_deps) == 0

# Автоматична перевірка при імпорті
_dependencies_ok = check_dependencies()

def get_system_info():
    """Отримати інформацію про систему та доступні ресурси"""
    info = {
        "version": __version__,
        "dependencies_ok": _dependencies_ok
    }
    
    try:
        import torch
        info["torch_version"] = torch.__version__
        info["cuda_available"] = torch.cuda.is_available()
        if torch.cuda.is_available():
            info["cuda_version"] = torch.version.cuda
            info["gpu_count"] = torch.cuda.device_count()
            info["gpu_name"] = torch.cuda.get_device_name(0) if torch.cuda.device_count() > 0 else None
    except ImportError:
        info["torch_version"] = "Not installed"
        info["cuda_available"] = False
    
    try:
        import psutil
        memory = psutil.virtual_memory()
        info["memory_total_gb"] = round(memory.total / (1024**3), 1)
        info["memory_available_gb"] = round(memory.available / (1024**3), 1)
    except ImportError:
        info["memory_total_gb"] = "Unknown"
        info["memory_available_gb"] = "Unknown"
    
    return info

# Налаштування логування за замовчуванням
import logging

def setup_default_logging(level=logging.INFO):
    """Налаштувати логування за замовчуванням"""
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Зменшити рівень логування для деяких бібліотек
    logging.getLogger("transformers").setLevel(logging.WARNING)
    logging.getLogger("torch").setLevel(logging.WARNING)

# Додаткові корисні функції
def list_available_models():
    """Список доступних моделей WhisperX"""
    return [
        "tiny", "tiny.en",
        "base", "base.en", 
        "small", "small.en",
        "medium", "medium.en",
        "large", "large-v1", "large-v2", "large-v3"
    ]

def list_supported_languages():
    """Список підтримуваних мов"""
    return [
        "en", "zh", "de", "es", "ru", "ko", "fr", "ja", "pt", "tr", "pl", "ca", "nl", 
        "ar", "sv", "it", "id", "hi", "fi", "vi", "he", "uk", "el", "ms", "cs", "ro", 
        "da", "hu", "ta", "no", "th", "ur", "hr", "bg", "lt", "la", "mi", "ml", "cy", 
        "sk", "te", "fa", "lv", "bn", "sr", "az", "sl", "kn", "et", "mk", "br", "eu", 
        "is", "hy", "ne", "mn", "bs", "kk", "sq", "sw", "gl", "mr", "pa", "si", "km", 
        "sn", "yo", "so", "af", "oc", "ka", "be", "tg", "sd", "gu", "am", "yi", "lo", 
        "uz", "fo", "ht", "ps", "tk", "nn", "mt", "sa", "lb", "my", "bo", "tl", "mg", 
        "as", "tt", "haw", "ln", "ha", "ba", "jw", "su"
    ]

# Показати інформацію при імпорті (тільки в debug режимі)
import os
if os.getenv("FORCED_ALIGN_DEBUG"):
    print(f"🚀 AI Video Lesson Generator v{__version__} ініціалізовано")
    if not _dependencies_ok:
        print("⚠️  Деякі залежності відсутні. Перевірте встановлення.")
    else:
        print("✅ Всі залежності доступні")
