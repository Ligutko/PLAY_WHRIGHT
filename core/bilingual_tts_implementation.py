"""
🌍 ДВОМОВНА ОЗВУЧКА - ДЕТАЛЬНИЙ ПРИКЛАД РЕАЛІЗАЦІЇ
Демонстрація різних підходів до створення українсько-англійського контенту
"""

import asyncio
import threading
from dataclasses import dataclass
from typing import List, Dict, Optional
from enum import Enum

class BilingualMode(Enum):
    """Режими двомовної озвучки"""
    SEQUENTIAL = "sequential"          # UA → EN → UA → EN
    PARALLEL = "parallel"              # UA + EN одночасно (стерео)
    PICTURE_IN_PICTURE = "pip"         # Основна мова + фонова
    TRANSLATION_OVERLAY = "overlay"    # Переклад поверх оригіналу
    ALTERNATING_SENTENCES = "alt_sent" # Чергування по реченнях

@dataclass
class BilingualBlock:
    """Блок двомовного контенту"""
    id: str
    ua_text: str
    en_text: str
    block_type: str  # intro, concept, example, conclusion
    priority_language: str = "ua"  # яка мова головна
    timing: Optional[Dict] = None
    audio_ua: Optional[str] = None
    audio_en: Optional[str] = None

class BilingualScriptParser:
    """
    Парсер сценаріїв з підтримкою різних форматів
    """
    
    def parse_markdown_format(self, script_text: str) -> List[BilingualBlock]:
        """
        Парсинг сценарію у Markdown форматі:
        
        # Вступ
        ## 🇺🇦 Українська
        Привіт! Сьогодні ми вивчаємо Python.
        
        ## 🇺🇸 English  
        Hello! Today we're learning Python.
        
        # Концепція 1
        ## 🇺🇦 Українська
        Змінна - це контейнер для даних.
        
        ## 🇺🇸 English
        A variable is a container for data.
        """
        blocks = []
        lines = script_text.split('\n')
        
        current_block = None
        current_section = None
        
        for line in lines:
            line = line.strip()
            
            # Новий розділ
            if line.startswith('# '):
                if current_block:
                    blocks.append(current_block)
                
                section_name = line[2:].strip()
                current_block = BilingualBlock(
                    id=f"block_{len(blocks)+1}",
                    ua_text="",
                    en_text="",
                    block_type=self.detect_block_type(section_name)
                )
                current_section = None
            
            # Українська секція
            elif line.startswith('## 🇺🇦'):
                current_section = "ua"
            
            # Англійська секція  
            elif line.startswith('## 🇺🇸'):
                current_section = "en"
            
            # Текст
            elif line and current_block and current_section:
                if current_section == "ua":
                    current_block.ua_text += line + " "
                elif current_section == "en":
                    current_block.en_text += line + " "
        
        if current_block:
            blocks.append(current_block)
            
        return blocks
    
    def parse_json_format(self, script_json: Dict) -> List[BilingualBlock]:
        """
        Парсинг JSON сценарію:
        
        {
            "lesson": {
                "intro": {
                    "ua": "Привіт! Сьогодні ми вивчаємо...",
                    "en": "Hello! Today we're learning...",
                    "type": "intro"
                },
                "concepts": [
                    {
                        "ua": "Змінна - це контейнер...",
                        "en": "A variable is a container...",
                        "type": "concept"
                    }
                ]
            }
        }
        """
        blocks = []
        lesson_data = script_json.get("lesson", {})
        
        # Intro
        if "intro" in lesson_data:
            intro = lesson_data["intro"]
            blocks.append(BilingualBlock(
                id="intro",
                ua_text=intro.get("ua", ""),
                en_text=intro.get("en", ""),
                block_type="intro"
            ))
        
        # Concepts
        for i, concept in enumerate(lesson_data.get("concepts", [])):
            blocks.append(BilingualBlock(
                id=f"concept_{i+1}",
                ua_text=concept.get("ua", ""),
                en_text=concept.get("en", ""),
                block_type="concept"
            ))
        
        return blocks
    
    def detect_block_type(self, section_name: str) -> str:
        """Визначення типу блоку за назвою"""
        section_lower = section_name.lower()
        
        if any(word in section_lower for word in ["вступ", "intro", "привіт", "hello"]):
            return "intro"
        elif any(word in section_lower for word in ["концепція", "concept", "поняття"]):
            return "concept"
        elif any(word in section_lower for word in ["приклад", "example", "демо"]):
            return "example"
        elif any(word in section_lower for word in ["висновок", "conclusion", "підсумок"]):
            return "conclusion"
        else:
            return "content"

class BilingualTTSEngine:
    """
    Двомовний TTS движок з різними стратегіями озвучки
    """
    
    def __init__(self, tts_manager):
        self.tts = tts_manager
        self.voice_profiles = {
            "ua_female": {"provider": "Google TTS", "language": "uk", "voice": "female"},
            "ua_male": {"provider": "Google TTS", "language": "uk", "voice": "male"},
            "en_female": {"provider": "ElevenLabs", "language": "en", "voice": "Rachel"},
            "en_male": {"provider": "ElevenLabs", "language": "en", "voice": "Drew"}
        }
        
    async def generate_bilingual_audio(self, 
                                     blocks: List[BilingualBlock], 
                                     mode: BilingualMode,
                                     voice_config: Dict) -> str:
        """
        Головна функція генерації двомовного аудіо
        """
        
        # Генерація аудіо для всіх блоків
        await self.generate_audio_for_blocks(blocks, voice_config)
        
        # Зведення залежно від режиму
        if mode == BilingualMode.SEQUENTIAL:
            return await self.create_sequential_audio(blocks)
        elif mode == BilingualMode.PARALLEL:
            return await self.create_parallel_audio(blocks)
        elif mode == BilingualMode.PICTURE_IN_PICTURE:
            return await self.create_pip_audio(blocks, voice_config)
        elif mode == BilingualMode.ALTERNATING_SENTENCES:
            return await self.create_alternating_audio(blocks)
        else:
            raise ValueError(f"Unsupported mode: {mode}")
    
    async def generate_audio_for_blocks(self, 
                                      blocks: List[BilingualBlock], 
                                      voice_config: Dict):
        """Генерація аудіо для всіх блоків"""
        
        tasks = []
        
        for block in blocks:
            # Українське аудіо
            ua_task = self.generate_single_audio(
                text=block.ua_text,
                language="uk",
                voice_profile=voice_config.get("ua_voice", "ua_female"),
                block=block,
                lang_suffix="ua"
            )
            tasks.append(ua_task)
            
            # Англійське аудіо
            en_task = self.generate_single_audio(
                text=block.en_text,
                language="en", 
                voice_profile=voice_config.get("en_voice", "en_female"),
                block=block,
                lang_suffix="en"
            )
            tasks.append(en_task)
        
        # Виконуємо всі задачі паралельно
        await asyncio.gather(*tasks)
    
    async def generate_single_audio(self, 
                                  text: str, 
                                  language: str,
                                  voice_profile: str, 
                                  block: BilingualBlock,
                                  lang_suffix: str):
        """Генерація одного аудіо фрагменту"""
        
        profile = self.voice_profiles[voice_profile]
        
        # Вибираємо провайдер
        self.tts.set_active_provider(profile["provider"])
        
        # Генеруємо аудіо
        audio_path = await self.tts.synthesize_async(
            text=text,
            language=language,
            voice=profile.get("voice"),
            output_path=f"temp_{block.id}_{lang_suffix}.wav"
        )
        
        # Зберігаємо шлях в блок
        if lang_suffix == "ua":
            block.audio_ua = audio_path
        else:
            block.audio_en = audio_path
    
    async def create_sequential_audio(self, blocks: List[BilingualBlock]) -> str:
        """
        Послідовна озвучка: UA → EN → UA → EN
        
        Результат:
        [UA Intro] → [pause] → [EN Intro] → [transition] → 
        [UA Concept] → [pause] → [EN Concept] → [transition] → ...
        """
        
        audio_sequence = []
        
        for i, block in enumerate(blocks):
            # Українська частина
            if block.audio_ua:
                audio_sequence.append({
                    "type": "audio",
                    "path": block.audio_ua,
                    "label": f"{block.id}_ua"
                })
                
                # Пауза після української
                audio_sequence.append({
                    "type": "silence", 
                    "duration": 0.8,
                    "label": "pause_after_ua"
                })
            
            # Англійська частина
            if block.audio_en:
                # Перехідний звук перед англійською
                audio_sequence.append({
                    "type": "transition",
                    "sound": "gentle_chime",
                    "label": "transition_to_en"
                })
                
                audio_sequence.append({
                    "type": "audio",
                    "path": block.audio_en,
                    "label": f"{block.id}_en"
                })
                
                # Довша пауза після блоку
                if i < len(blocks) - 1:  # Не після останнього
                    audio_sequence.append({
                        "type": "silence",
                        "duration": 1.5,
                        "label": "pause_between_blocks"
                    })
        
        return await self.render_audio_sequence(audio_sequence, "sequential_output.wav")
    
    async def create_parallel_audio(self, blocks: List[BilingualBlock]) -> str:
        """
        Паралельна озвучка: UA + EN одночасно (стерео)
        
        Результат:
        Left Channel: [UA Intro] → [UA Concept] → ...
        Right Channel: [EN Intro] → [EN Concept] → ...
        """
        
        # Створюємо дві доріжки
        ua_track = []
        en_track = []
        
        for block in blocks:
            if block.audio_ua:
                ua_track.append({
                    "type": "audio",
                    "path": block.audio_ua
                })
            
            if block.audio_en:
                en_track.append({
                    "type": "audio", 
                    "path": block.audio_en
                })
            
            # Синхронізаційна пауза
            ua_track.append({"type": "silence", "duration": 1.0})
            en_track.append({"type": "silence", "duration": 1.0})
        
        # Рендеримо окремо
        ua_mono = await self.render_audio_sequence(ua_track, "temp_ua_track.wav")
        en_mono = await self.render_audio_sequence(en_track, "temp_en_track.wav")
        
        # Створюємо стерео
        return await self.create_stereo_mix(ua_mono, en_mono, "parallel_output.wav")
    
    async def create_pip_audio(self, 
                             blocks: List[BilingualBlock], 
                             voice_config: Dict) -> str:
        """
        Picture-in-Picture озвучка: основна мова + фонова
        
        Результат:
        Основна мова (100% гучність) + фонова мова (30% гучність, затримка)
        """
        
        primary_lang = voice_config.get("primary_language", "ua")
        secondary_lang = "en" if primary_lang == "ua" else "ua"
        
        primary_track = []
        secondary_track = []
        
        for block in blocks:
            primary_audio = block.audio_ua if primary_lang == "ua" else block.audio_en
            secondary_audio = block.audio_en if primary_lang == "ua" else block.audio_ua
            
            if primary_audio:
                primary_track.append({
                    "type": "audio",
                    "path": primary_audio,
                    "volume": 1.0
                })
            
            if secondary_audio:
                # Фонова мова з затримкою та зниженою гучністю
                secondary_track.append({
                    "type": "silence",
                    "duration": 0.5  # Затримка
                })
                secondary_track.append({
                    "type": "audio",
                    "path": secondary_audio,
                    "volume": 0.3,  # 30% гучності
                    "filter": "lowpass"  # Приглушений звук
                })
            
            # Пауза між блоками
            primary_track.append({"type": "silence", "duration": 2.0})
            secondary_track.append({"type": "silence", "duration": 2.0})
        
        # Рендеримо треки
        primary_rendered = await self.render_audio_sequence(primary_track, "temp_primary.wav")
        secondary_rendered = await self.render_audio_sequence(secondary_track, "temp_secondary.wav")
        
        # Мікшування
        return await self.mix_audio_tracks(
            primary_rendered, 
            secondary_rendered, 
            "pip_output.wav",
            primary_volume=1.0,
            secondary_volume=0.3
        )
    
    async def create_alternating_audio(self, blocks: List[BilingualBlock]) -> str:
        """
        Чергування по реченнях: UA речення → EN речення → UA речення...
        
        Результат:
        [UA sent1] → [EN sent1] → [UA sent2] → [EN sent2] → ...
        """
        
        audio_sequence = []
        
        for block in blocks:
            # Розбиваємо на речення
            ua_sentences = self.split_into_sentences(block.ua_text)
            en_sentences = self.split_into_sentences(block.en_text)
            
            # Генеруємо аудіо для кожного речення
            for i in range(max(len(ua_sentences), len(en_sentences))):
                # Українське речення
                if i < len(ua_sentences):
                    ua_sent_audio = await self.generate_sentence_audio(
                        ua_sentences[i], "uk", f"{block.id}_ua_sent_{i}"
                    )
                    audio_sequence.append({
                        "type": "audio",
                        "path": ua_sent_audio
                    })
                    audio_sequence.append({
                        "type": "silence", 
                        "duration": 0.3
                    })
                
                # Англійське речення
                if i < len(en_sentences):
                    en_sent_audio = await self.generate_sentence_audio(
                        en_sentences[i], "en", f"{block.id}_en_sent_{i}"
                    )
                    audio_sequence.append({
                        "type": "audio", 
                        "path": en_sent_audio
                    })
                    audio_sequence.append({
                        "type": "silence",
                        "duration": 0.5
                    })
        
        return await self.render_audio_sequence(audio_sequence, "alternating_output.wav")

class AudioRenderer:
    """
    Рендерер аудіо з різними ефектами та обробкою
    """
    
    def __init__(self):
        self.sample_rate = 22050
        self.bit_depth = 16
        
    async def render_audio_sequence(self, sequence: List[Dict], output_path: str) -> str:
        """Рендеринг послідовності аудіо елементів"""
        
        import numpy as np
        import soundfile as sf
        
        final_audio = np.array([])
        
        for element in sequence:
            if element["type"] == "audio":
                # Завантажуємо аудіо файл
                audio_data, sr = sf.read(element["path"])
                
                # Застосовуємо ефекти
                if "volume" in element:
                    audio_data *= element["volume"]
                    
                if "filter" in element:
                    audio_data = self.apply_filter(audio_data, element["filter"])
                
                final_audio = np.concatenate([final_audio, audio_data])
                
            elif element["type"] == "silence":
                # Генеруємо тишу
                silence_samples = int(element["duration"] * self.sample_rate)
                silence = np.zeros(silence_samples)
                final_audio = np.concatenate([final_audio, silence])
                
            elif element["type"] == "transition":
                # Генеруємо перехідний звук
                transition_audio = self.generate_transition_sound(element["sound"])
                final_audio = np.concatenate([final_audio, transition_audio])
        
        # Нормалізація
        final_audio = self.normalize_audio(final_audio)
        
        # Збереження
        sf.write(output_path, final_audio, self.sample_rate)
        
        return output_path
    
    def apply_filter(self, audio_data, filter_type):
        """Застосування аудіо фільтрів"""
        
        if filter_type == "lowpass":
            # Низькочастотний фільтр (приглушення)
            from scipy import signal
            nyquist = self.sample_rate / 2
            cutoff = 3000  # 3kHz cutoff
            b, a = signal.butter(4, cutoff / nyquist, btype='low')
            return signal.filtfilt(b, a, audio_data)
            
        elif filter_type == "highpass":
            # Високочастотний фільтр
            from scipy import signal
            nyquist = self.sample_rate / 2  
            cutoff = 200  # 200Hz cutoff
            b, a = signal.butter(4, cutoff / nyquist, btype='high')
            return signal.filtfilt(b, a, audio_data)
        
        return audio_data
    
    def generate_transition_sound(self, sound_type):
        """Генерація перехідних звуків"""
        
        import numpy as np
        
        duration = 0.5  # секунди
        t = np.linspace(0, duration, int(self.sample_rate * duration))
        
        if sound_type == "gentle_chime":
            # М'який дзвіночок
            freq1 = 800  # Hz
            freq2 = 1200
            wave1 = np.sin(2 * np.pi * freq1 * t)
            wave2 = np.sin(2 * np.pi * freq2 * t)
            envelope = np.exp(-t * 4)  # Затухання
            return (wave1 + wave2) * envelope * 0.3
            
        elif sound_type == "whoosh":
            # Звук "whoosh"
            noise = np.random.normal(0, 0.1, len(t))
            envelope = np.exp(-t * 3)
            return noise * envelope * 0.2
        
        return np.zeros(len(t))
    
    def normalize_audio(self, audio_data):
        """Нормалізація аудіо"""
        
        import numpy as np
        
        max_val = np.max(np.abs(audio_data))
        if max_val > 0:
            return audio_data / max_val * 0.95  # Запобігання clipping
        return audio_data

# === ПРИКЛАД ВИКОРИСТАННЯ ===

class BilingualLessonGenerator:
    """
    Головний клас для генерації двомовних уроків
    """
    
    def __init__(self, tts_manager):
        self.parser = BilingualScriptParser()
        self.tts_engine = BilingualTTSEngine(tts_manager)
        self.renderer = AudioRenderer()
        
    async def generate_lesson(self, 
                            script_content: str, 
                            mode: BilingualMode = BilingualMode.SEQUENTIAL,
                            voice_config: Dict = None) -> Dict:
        """
        Генерація повного двомовного уроку
        
        Returns:
            Dict з інформацією про згенерований урок
        """
        
        if voice_config is None:
            voice_config = {
                "ua_voice": "ua_female",
                "en_voice": "en_female", 
                "primary_language": "ua"
            }
        
        # 1. Парсинг сценарію
        blocks = self.parser.parse_markdown_format(script_content)
        
        # 2. Генерація аудіо
        output_path = await self.tts_engine.generate_bilingual_audio(
            blocks, mode, voice_config
        )
        
        # 3. Аналіз результату
        lesson_info = await self.analyze_generated_lesson(output_path, blocks)
        
        return {
            "audio_path": output_path,
            "mode": mode.value,
            "blocks_count": len(blocks),
            "total_duration": lesson_info["duration"],
            "languages": ["uk", "en"],
            "voice_config": voice_config,
            "blocks": blocks
        }
    
    async def analyze_generated_lesson(self, audio_path: str, blocks: List[BilingualBlock]) -> Dict:
        """Аналіз згенерованого уроку"""
        
        import soundfile as sf
        
        # Отримуємо інформацію про аудіо
        audio_info = sf.info(audio_path)
        
        return {
            "duration": audio_info.duration,
            "sample_rate": audio_info.samplerate,
            "channels": audio_info.channels,
            "blocks_analyzed": len(blocks),
            "estimated_words": sum(
                len(block.ua_text.split()) + len(block.en_text.split()) 
                for block in blocks
            )
        }

# === ПРИКЛАД СЦЕНАРІЮ ===

EXAMPLE_BILINGUAL_SCRIPT = """
# Вступ до Python

## 🇺🇦 Українська
Привіт! Мене звати Анна, і сьогодні ми разом вивчатимемо основи програмування на Python. Python - це потужна та зрозуміла мова програмування, яка ідеально підходить для початківців.

## 🇺🇸 English
Hello! My name is Anna, and today we'll be learning Python programming basics together. Python is a powerful and intuitive programming language that's perfect for beginners.

# Концепція: Змінні

## 🇺🇦 Українська
Змінна - це як коробка, в якій ми зберігаємо дані. Уявіть, що у вас є коробка з наліпкою "ім'я", і в цій коробці лежить папірець з написом "Іван".

## 🇺🇸 English
A variable is like a box where we store data. Imagine you have a box labeled "name", and inside this box there's a piece of paper with "John" written on it.

# Приклад коду

## 🇺🇦 Українська
Давайте подивимося на простий приклад. Ми створимо змінну "ім'я" та присвоїмо їй значення "Марія".

## 🇺🇸 English
Let's look at a simple example. We'll create a variable called "name" and assign it the value "Maria".

# Висновок

## 🇺🇦 Українська
Сьогодні ми дізналися, що таке змінні в Python. У наступному уроці ми вивчимо різні типи даних. Дякую за увагу!

## 🇺🇸 English
Today we learned about variables in Python. In the next lesson, we'll explore different data types. Thank you for your attention!
"""

# === ДЕМОНСТРАЦІЯ ===

async def demo_bilingual_generation():
    """Демонстрація роботи двомовного генератора"""
    
    print("🌍 Демонстрація двомовного TTS генератора")
    print("=" * 50)
    
    # Ініціалізація (заглушка)
    class MockTTSManager:
        async def synthesize_async(self, text, language, voice, output_path):
            print(f"🎤 Синтезую: {text[:30]}... ({language}, {voice})")
            return output_path
            
        def set_active_provider(self, provider):
            print(f"🔧 Встановлено провайдер: {provider}")
    
    # Створення генератора
    generator = BilingualLessonGenerator(MockTTSManager())
    
    # Тестування різних режимів
    modes = [
        BilingualMode.SEQUENTIAL,
        BilingualMode.PARALLEL, 
        BilingualMode.PICTURE_IN_PICTURE,
        BilingualMode.ALTERNATING_SENTENCES
    ]
    
    for mode in modes:
        print(f"\n🎯 Тестування режиму: {mode.value}")
        
        voice_config = {
            "ua_voice": "ua_female",
            "en_voice": "en_female",
            "primary_language": "ua"
        }
        
        result = await generator.generate_lesson(
            EXAMPLE_BILINGUAL_SCRIPT,
            mode=mode,
            voice_config=voice_config
        )
        
        print(f"✅ Згенеровано: {result['audio_path']}")
        print(f"📊 Блоків: {result['blocks_count']}")
        print(f"⏱️ Тривалість: {result['total_duration']:.1f}с")

if __name__ == "__main__":
    print("🎤 Двомовна TTS система - Демонстрація")
    print("Цей файл демонструє архітектуру двомовної озвучки")
    print("Для запуску реальної демонстрації розкоментуйте наступну лінію:")
    # asyncio.run(demo_bilingual_generation())
