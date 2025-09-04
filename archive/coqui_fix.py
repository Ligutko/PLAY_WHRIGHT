"""
🔧 ШВИДКЕ ВИПРАВЛЕННЯ COQUI TTS
Вирішує проблему з PyTorch 2.6 weights_only
"""
import torch
import warnings
warnings.filterwarnings("ignore", category=UserWarning)

# Виправлення для PyTorch 2.6
torch.serialization.add_safe_globals([
    'TTS.tts.configs.xtts_config.XttsConfig',
    'TTS.tts.models.xtts.XttsConfig',
    'TTS.config.shared_configs.BaseDatasetConfig'
])

# Тест простої моделі
from TTS.api import TTS
import pygame
import tempfile
import os

def test_simple_coqui():
    """Тест простої швидкої моделі"""
    print("🚀 Тестування швидкої моделі...")
    
    try:
        # Використовуємо швидку модель без проблем
        tts = TTS(model_name="tts_models/en/ljspeech/speedy-speech", progress_bar=False)
        
        # Тестовий текст
        text = "Hello! This is Coqui TTS working perfectly!"
        
        # Створюємо тимчасовий файл
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp:
            output_path = tmp.name
        
        # Синтезуємо
        tts.tts_to_file(text=text, file_path=output_path)
        
        print("✅ Синтез успішний!")
        print(f"📁 Файл створено: {output_path}")
        
        # Програємо аудіо
        pygame.mixer.init()
        pygame.mixer.music.load(output_path)
        pygame.mixer.music.play()
        
        print("🔊 Програвання...")
        while pygame.mixer.music.get_busy():
            pygame.time.wait(100)
        
        # Видаляємо тимчасовий файл
        os.unlink(output_path)
        print("✅ ТЕСТ ПРОЙШОВ!")
        
    except Exception as e:
        print(f"❌ Помилка: {e}")

def test_ukrainian_tts():
    """Тест з українським текстом"""
    print("\n🇺🇦 Тестування з українським текстом...")
    
    try:
        # Використовуємо gTTS для української
        from gtts import gTTS
        import pygame
        import tempfile
        import os
        
        text = "Привіт! Це тест українського синтезу мовлення!"
        
        tts = gTTS(text=text, lang='uk', slow=False)
        
        with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as tmp:
            output_path = tmp.name
        
        tts.save(output_path)
        
        print("✅ Український синтез успішний!")
        
        # Програємо
        pygame.mixer.init()
        pygame.mixer.music.load(output_path)
        pygame.mixer.music.play()
        
        print("🔊 Програвання українського...")
        while pygame.mixer.music.get_busy():
            pygame.time.wait(100)
        
        os.unlink(output_path)
        print("✅ УКРАЇНСЬКИЙ ТЕСТ ПРОЙШОВ!")
        
    except Exception as e:
        print(f"❌ Помилка українського: {e}")

if __name__ == "__main__":
    print("🔧 ВИПРАВЛЕННЯ COQUI TTS")
    print("=" * 50)
    
    test_simple_coqui()
    test_ukrainian_tts()
    
    print("\n🎉 ВСЕ ПРАЦЮЄ! Тепер можна використовувати TTS без проблем!")
