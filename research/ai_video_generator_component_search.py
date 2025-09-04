"""
AI Video Lesson Generator - Аналіз проєкту та план пошуку компонентів
====================================================================

На основі проєктної специфікації визначено 5 основних модулів:

1. Text Generation (LLM)
2. Text-to-Speech (TTS) 
3. Chunking & Synchronization (NLP + Audio Alignment)
4. Video Rendering
5. Task Dispatcher / Batch Processing

Кожен модуль потребує специфічних компонентів з GitHub
"""

import asyncio
import json
from github_api_search import GitHubAPISearcher, analyze_repositories

class ComponentSearchPlan:
    """План пошуку компонентів для AI Video Lesson Generator"""
    
    def __init__(self):
        self.modules = {
            "text_generation": {
                "name": "📝 Text Generation (LLM)",
                "description": "Генерація сценаріїв для відеоуроків",
                "required_tech": ["Ollama", "OpenHermes", "Mistral", "Phi-3", "LLAMA", "OpenAI", "Claude"],
                "search_queries": [
                    "ollama python client integration",
                    "openai gpt python wrapper",
                    "claude anthropic python sdk",
                    "local llm inference python",
                    "mistral phi-3 python integration",
                    "llama model python client",
                    "lesson script generation ai",
                    "educational content generation llm"
                ],
                "min_stars": 100,
                "criteria": "Інтеграція з LLM моделями, підтримка локальних та хмарних API"
            },
            
            "text_to_speech": {
                "name": "🔊 Text-to-Speech (TTS)",
                "description": "Озвучка сценаріїв",
                "required_tech": ["Coqui TTS", "Bark", "XTTS", "Silero", "ElevenLabs"],
                "search_queries": [
                    "coqui tts python integration",
                    "bark text to speech python",
                    "xtts voice cloning python",
                    "silero tts models python",
                    "elevenlabs api python sdk",
                    "tortoise tts python implementation",
                    "voice synthesis python library",
                    "multilingual tts python"
                ],
                "min_stars": 50,
                "criteria": "Підтримка української мови, якість голосу, швидкість синтезу"
            },
            
            "chunking_sync": {
                "name": "⏱️ Chunking & Synchronization", 
                "description": "Розбиття тексту та синхронізація з аудіо",
                "required_tech": ["spaCy", "sentence-transformers", "Whisper", "WhisperX", "aeneas", "langdetect"],
                "search_queries": [
                    "spacy nlp text chunking python",
                    "sentence transformers semantic segmentation",
                    "whisper forced alignment python",
                    "whisperx word level timestamps",
                    "aeneas audio text alignment",
                    "langdetect multilingual detection",
                    "audio subtitle synchronization python",
                    "speech text alignment python"
                ],
                "min_stars": 50,
                "criteria": "Точність синхронізації, підтримка мов, word-level timestamps"
            },
            
            "video_rendering": {
                "name": "🎬 Video Rendering",
                "description": "Створення фінального відео з субтитрами",
                "required_tech": ["MoviePy", "FFmpeg", "Manim", "Pillow", "OpenCV"],
                "search_queries": [
                    "moviepy video editing python",
                    "ffmpeg python wrapper",
                    "manim mathematical animation",
                    "pillow image processing python",
                    "opencv video processing python",
                    "subtitle animation python",
                    "video composition python library",
                    "animated subtitles python"
                ],
                "min_stars": 100,
                "criteria": "Якість рендерингу, анімація субтитрів, продуктивність"
            },
            
            "task_dispatcher": {
                "name": "⚙️ Task Dispatcher & GUI",
                "description": "Пакетна обробка та інтерфейс користувача",
                "required_tech": ["PyQt6", "PySide6", "DearPyGui", "FastAPI", "asyncio", "multiprocessing"],
                "search_queries": [
                    "pyqt6 desktop application python",
                    "pyside6 qt python gui",
                    "dearpygui immediate mode gui python",
                    "fastapi async web framework",
                    "asyncio task queue python",
                    "multiprocessing parallel python",
                    "batch video processing python",
                    "desktop gui video editor python"
                ],
                "min_stars": 200,
                "criteria": "Стабільність GUI, продуктивність, кросплатформеність"
            }
        }
    
    def get_all_search_queries(self):
        """Отримати всі пошукові запити для всіх модулів"""
        all_queries = []
        for module_name, module_data in self.modules.items():
            all_queries.extend(module_data["search_queries"])
        return all_queries
    
    def get_module_queries(self, module_name):
        """Отримати запити для конкретного модуля"""
        if module_name in self.modules:
            return self.modules[module_name]["search_queries"]
        return []
    
    def print_search_plan(self):
        """Вивести план пошуку"""
        print("🚀 ПЛАН ПОШУКУ КОМПОНЕНТІВ ДЛЯ AI VIDEO LESSON GENERATOR")
        print("="*80)
        
        for i, (module_key, module_data) in enumerate(self.modules.items(), 1):
            print(f"\n{i}. {module_data['name']}")
            print(f"   📝 Опис: {module_data['description']}")
            print(f"   🔧 Технології: {', '.join(module_data['required_tech'][:3])}...")
            print(f"   ⭐ Мін. зірок: {module_data['min_stars']}")
            print(f"   🎯 Критерії: {module_data['criteria']}")
            print(f"   🔍 Запитів: {len(module_data['search_queries'])}")
        
        total_queries = sum(len(m["search_queries"]) for m in self.modules.values())
        print(f"\n📊 Загалом запитів для пошуку: {total_queries}")

async def search_module_components(module_name, search_plan):
    """Пошук компонентів для конкретного модуля"""
    
    if module_name not in search_plan.modules:
        print(f"❌ Модуль {module_name} не знайдено!")
        return []
    
    module_data = search_plan.modules[module_name]
    print(f"\n🔍 ПОШУК КОМПОНЕНТІВ: {module_data['name']}")
    print("="*60)
    
    async with GitHubAPISearcher() as searcher:
        repos = await searcher.search_repositories(
            module_data["search_queries"], 
            min_stars=module_data["min_stars"]
        )
    
    # Фільтрація та аналіз
    analysis = analyze_repositories(repos)
    
    # Збереження результатів
    filename = f"{module_name}_components.json"
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump({
            "module": module_data,
            "analysis": analysis,
            "repositories": repos
        }, f, indent=2, ensure_ascii=False, default=str)
    
    print(f"💾 Результати збережено в: {filename}")
    
    # Показати топ результати
    print(f"\n🏆 ТОП-3 КОМПОНЕНТИ ДЛЯ {module_data['name']}")
    print("-"*50)
    
    top_repos = analysis["top_recommendations"][:3]
    for i, repo in enumerate(top_repos, 1):
        print(f"{i}. **{repo['full_name']}** ⭐ {repo['stars']}")
        print(f"   📝 {repo['description'][:80]}...")
        print(f"   📜 Ліцензія: {repo['license']}")
        
    return analysis["top_recommendations"]

async def search_all_components():
    """Пошук всіх компонентів по черзі"""
    
    search_plan = ComponentSearchPlan()
    search_plan.print_search_plan()
    
    print(f"\n🎬 ПОЧИНАЄМО ПОШУК КОМПОНЕНТІВ...")
    print("="*80)
    
    all_results = {}
    
    for module_name in search_plan.modules.keys():
        try:
            results = await search_module_components(module_name, search_plan)
            all_results[module_name] = results
            
            # Пауза між модулями
            await asyncio.sleep(2)
            
        except Exception as e:
            print(f"❌ Помилка при пошуку {module_name}: {e}")
            all_results[module_name] = []
    
    # Загальний звіт
    print(f"\n📋 ПІДСУМКОВИЙ ЗВІТ")
    print("="*50)
    
    for module_name, results in all_results.items():
        module_data = search_plan.modules[module_name]
        print(f"{module_data['name']}: {len(results)} компонентів знайдено")
    
    # Збереження загального звіту
    with open('ai_video_generator_full_analysis.json', 'w', encoding='utf-8') as f:
        json.dump({
            "project": "AI Video Lesson Generator",
            "search_date": "2025-08-11",
            "modules_analyzed": len(search_plan.modules),
            "total_components_found": sum(len(r) for r in all_results.values()),
            "results": all_results,
            "search_plan": search_plan.modules
        }, f, indent=2, ensure_ascii=False, default=str)
    
    print(f"\n🎯 Повний аналіз збережено в: ai_video_generator_full_analysis.json")
    
    return all_results

def create_integration_roadmap(results):
    """Створити план інтеграції знайдених компонентів"""
    
    roadmap = {
        "phase_1": "Базова функціональність",
        "phase_2": "Розширені можливості", 
        "phase_3": "Оптимізація та покращення",
        "recommendations": {}
    }
    
    # Аналіз та рекомендації по модулях
    for module_name, components in results.items():
        if components:
            top_component = components[0]  # Найкращий компонент
            roadmap["recommendations"][module_name] = {
                "primary": top_component["full_name"],
                "stars": top_component["stars"],
                "license": top_component["license"],
                "integration_priority": "high" if top_component["stars"] > 1000 else "medium"
            }
    
    return roadmap

if __name__ == "__main__":
    # Можна запустити пошук для всіх модулів або конкретного
    import sys
    
    if len(sys.argv) > 1:
        module_name = sys.argv[1]
        search_plan = ComponentSearchPlan()
        asyncio.run(search_module_components(module_name, search_plan))
    else:
        asyncio.run(search_all_components())
