"""
🔍 HUGGINGFACE TTS RESEARCH TOOL
==============================

Дослідження найкращих TTS моделей HuggingFace
"""

import requests
import json
from datetime import datetime

def research_huggingface_tts():
    """Дослідження доступних TTS моделей"""
    
    print("🔍 ДОСЛІДЖЕННЯ HUGGINGFACE TTS МОДЕЛЕЙ...")
    print("=" * 60)
    
    # Топ TTS моделі на HuggingFace
    models_to_check = [
        # Microsoft моделі
        "microsoft/speecht5_tts",
        "microsoft/speecht5_vc",
        
        # Meta/Facebook моделі  
        "facebook/mms-tts-eng",
        "facebook/mms-tts-ukr", 
        "facebook/fastspeech2-en-ljspeech",
        
        # Suno (найкращі для емоцій)
        "suno/bark",
        "suno/bark-small",
        
        # NVIDIA моделі
        "nvidia/tts_en_fastpitch",
        "nvidia/tts_en_tacotron2",
        
        # Coqui TTS
        "coqui/XTTS-v2",
        
        # ESPnet моделі
        "espnet/kan-bayashi_ljspeech_vits",
        "espnet/kan-bayashi_ljspeech_tacotron2",
        
        # Новіші моделі
        "parler-tts/parler_tts_mini_v0.1",
        "microsoft/DialoGPT-medium",
        
        # Українські моделі
        "ukrainian-nlp/tts-tacotron2-uk",
        
        # Multilingual моделі
        "facebook/mms-tts",
        "microsoft/speecht5_tts_multilingual"
    ]
    
    available_models = []
    
    for model in models_to_check:
        try:
            print(f"\n🔍 Перевіряю: {model}")
            
            # Перевірка існування моделі
            url = f"https://huggingface.co/api/models/{model}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                model_info = response.json()
                
                # Перевірка чи це TTS модель
                tags = model_info.get('tags', [])
                pipeline_tag = model_info.get('pipeline_tag', '')
                
                if 'text-to-speech' in tags or pipeline_tag == 'text-to-speech':
                    downloads = model_info.get('downloads', 0)
                    likes = model_info.get('likes', 0)
                    
                    print(f"✅ {model}")
                    print(f"   📊 Завантажень: {downloads:,}")
                    print(f"   ❤️ Лайків: {likes}")
                    print(f"   🏷️ Теги: {', '.join(tags[:5])}")
                    
                    available_models.append({
                        'name': model,
                        'downloads': downloads,
                        'likes': likes,
                        'tags': tags
                    })
                else:
                    print(f"⚠️ {model} - не TTS модель")
            else:
                print(f"❌ {model} - не знайдено ({response.status_code})")
                
        except Exception as e:
            print(f"❌ {model} - помилка: {e}")
    
    # Сортування за популярністю
    available_models.sort(key=lambda x: x['downloads'] + x['likes'], reverse=True)
    
    print(f"\n🏆 ТОП ДОСТУПНИХ TTS МОДЕЛЕЙ:")
    print("=" * 60)
    
    for i, model in enumerate(available_models[:10], 1):
        print(f"{i}. {model['name']}")
        print(f"   📈 Популярність: {model['downloads'] + model['likes']:,}")
        print()
    
    # Перевірка інференс API
    print("\n🤖 ПЕРЕВІРКА INFERENCE API...")
    print("=" * 60)
    
    test_models = [
        "microsoft/speecht5_tts",
        "suno/bark-small", 
        "facebook/mms-tts-eng"
    ]
    
    for model in test_models:
        try:
            print(f"\n🧪 Тестую Inference API: {model}")
            url = f"https://api-inference.huggingface.co/models/{model}"
            
            # Тестовий запит без авторизації
            response = requests.post(
                url, 
                json={"inputs": "Hello world"},
                timeout=15
            )
            
            print(f"   📊 Статус: {response.status_code}")
            print(f"   📋 Заголовки: {dict(response.headers)}")
            
            if response.status_code == 200:
                print(f"   ✅ Працює! Розмір відповіді: {len(response.content)} байт")
            elif response.status_code == 503:
                print(f"   ⏳ Модель завантажується")
            elif response.status_code == 401:
                print(f"   🔐 Потребує авторизації")
            elif response.status_code == 429:
                print(f"   🚫 Ліміт запитів")
            else:
                print(f"   ❌ Помилка: {response.text[:100]}")
                
        except Exception as e:
            print(f"   ❌ Помилка: {e}")
    
    # Альтернативи
    print(f"\n🌟 РЕКОМЕНДАЦІЇ ДЛЯ ВИСОКОЇ ЯКОСТІ:")
    print("=" * 60)
    print("1. 🥇 SUNO BARK - найкращий для емоцій та природності")
    print("2. 🥈 Microsoft SpeechT5 - швидкий та якісний")
    print("3. 🥉 Facebook MMS - підтримка багатьох мов")
    print()
    print("🔧 АЛЬТЕРНАТИВИ ЯКЩО HUGGINGFACE НЕ ПРАЦЮЄ:")
    print("• Localtunnel + Local TTS сервер")
    print("• Google Cloud TTS API")  
    print("• Azure Cognitive Services")
    print("• Amazon Polly")
    print("• Coqui TTS (локальна установка)")

if __name__ == "__main__":
    research_huggingface_tts()
