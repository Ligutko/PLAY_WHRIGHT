"""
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
        
        print(f"\n🎉 Успіх! Відтворіть файл: {output_file}")
        
    except Exception as e:
        print(f"❌ Помилка: {e}")
        print("💡 Переконайтеся що TTS library встановлена: pip install TTS")

if __name__ == "__main__":
    main()
