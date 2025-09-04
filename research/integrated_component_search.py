"""
Інтегрований пошук компонентів AI Video Lesson Generator
=======================================================

Поетапний пошук компонентів для всіх 5 модулів проєкту
"""

import asyncio
import json
from github_api_search import GitHubAPISearcher, analyze_repositories

class ModuleComponentSearcher:
    """Пошук компонентів по модулях"""
    
    def __init__(self):
        self.modules = {
            "text_generation": {
                "name": "📝 Text Generation (LLM)",
                "queries": [
                    "ollama python client",
                    "openai python sdk", 
                    "anthropic claude python",
                    "llm inference python",
                    "local llm server python",
                    "llama cpp python"
                ],
                "min_stars": 100
            },
            "text_to_speech": {
                "name": "🔊 Text-to-Speech (TTS)",
                "queries": [
                    "coqui tts python",
                    "bark voice synthesis python",
                    "elevenlabs python sdk",
                    "XTTS voice cloning",
                    "silero tts python",
                    "tortoise tts python"
                ],
                "min_stars": 50
            },
            "chunking_sync": {
                "name": "⏱️ Chunking & Synchronization",
                "queries": [
                    "whisper forced alignment",
                    "whisperx word timestamps",
                    "subtitle synchronization python",
                    "speech text alignment",
                    "aeneas forced alignment",
                    "spacy text chunking"
                ],
                "min_stars": 50
            },
            "video_rendering": {
                "name": "🎬 Video Rendering",
                "queries": [
                    "moviepy video editing",
                    "ffmpeg python wrapper",
                    "subtitle animation python",
                    "manim animation library",
                    "video composition python",
                    "animated subtitles"
                ],
                "min_stars": 100
            },
            "task_dispatcher": {
                "name": "⚙️ Task Dispatcher & GUI",
                "queries": [
                    "pyqt6 desktop application",
                    "fastapi async framework",
                    "python task queue",
                    "dearpygui gui python",
                    "pyside6 qt application",
                    "asyncio task scheduler"
                ],
                "min_stars": 100
            }
        }
    
    async def search_module(self, module_name):
        """Пошук компонентів для конкретного модуля"""
        
        if module_name not in self.modules:
            print(f"❌ Модуль {module_name} не знайдено!")
            return []
        
        module = self.modules[module_name]
        print(f"\n🔍 ПОШУК: {module['name']}")
        print("="*60)
        
        async with GitHubAPISearcher() as searcher:
            try:
                repos = await searcher.search_repositories(
                    module["queries"], 
                    min_stars=module["min_stars"]
                )
                
                analysis = analyze_repositories(repos)
                
                # Збереження результатів
                result_file = f"{module_name}_components_found.json"
                with open(result_file, 'w', encoding='utf-8') as f:
                    json.dump({
                        "module": module,
                        "analysis": analysis,
                        "repositories": repos,
                        "search_date": "2025-08-11"
                    }, f, indent=2, ensure_ascii=False, default=str)
                
                print(f"💾 Результати збережено: {result_file}")
                
                # Показати топ результати
                if analysis["top_recommendations"]:
                    print(f"\n🏆 ТОП-3 КОМПОНЕНТИ:")
                    print("-"*40)
                    
                    for i, repo in enumerate(analysis["top_recommendations"][:3], 1):
                        print(f"{i}. **{repo['full_name']}** ⭐ {repo['stars']}")
                        print(f"   📝 {repo['description'][:70]}...")
                        print(f"   📜 {repo['license']}")
                        print()
                else:
                    print("⚠️ Компоненти не знайдено")
                
                return analysis["top_recommendations"]
                
            except Exception as e:
                print(f"❌ Помилка пошуку: {e}")
                return []
    
    async def search_all_modules(self):
        """Пошук компонентів для всіх модулів"""
        
        print("🚀 AI VIDEO LESSON GENERATOR - ПОВНИЙ ПОШУК КОМПОНЕНТІВ")
        print("="*80)
        
        all_results = {}
        
        for module_name in self.modules.keys():
            try:
                results = await self.search_module(module_name)
                all_results[module_name] = results
                
                # Пауза між модулями
                await asyncio.sleep(3)
                
            except Exception as e:
                print(f"❌ Помилка модуля {module_name}: {e}")
                all_results[module_name] = []
        
        # Створити підсумковий звіт
        self.create_integration_report(all_results)
        
        return all_results
    
    def create_integration_report(self, results):
        """Створити звіт з рекомендаціями інтеграції"""
        
        report = {
            "project": "AI Video Lesson Generator",
            "analysis_date": "2025-08-11",
            "modules_analyzed": len(self.modules),
            "integration_recommendations": {},
            "implementation_roadmap": {
                "phase_1": "Базові компоненти",
                "phase_2": "Розширена функціональність",
                "phase_3": "Оптимізація та покращення"
            }
        }
        
        # Аналіз кожного модуля
        for module_name, components in results.items():
            module_info = self.modules[module_name]
            
            if components:
                top_choice = components[0]
                report["integration_recommendations"][module_name] = {
                    "module_name": module_info["name"],
                    "primary_component": top_choice["full_name"],
                    "stars": top_choice["stars"],
                    "license": top_choice["license"],
                    "integration_priority": self.get_priority(top_choice["stars"]),
                    "alternatives": [c["full_name"] for c in components[1:3]],
                    "implementation_notes": self.get_implementation_notes(module_name, top_choice)
                }
            else:
                report["integration_recommendations"][module_name] = {
                    "module_name": module_info["name"],
                    "status": "no_components_found",
                    "manual_research_needed": True
                }
        
        # Збереження звіту
        with open('ai_video_generator_integration_report.json', 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print(f"\n📋 ІНТЕГРАЦІЙНИЙ ЗВІТ")
        print("="*50)
        
        found_modules = sum(1 for r in results.values() if r)
        total_components = sum(len(r) for r in results.values())
        
        print(f"✅ Модулів з компонентами: {found_modules}/{len(self.modules)}")
        print(f"🔍 Загалом компонентів знайдено: {total_components}")
        print(f"📄 Звіт збережено: ai_video_generator_integration_report.json")
        
        # Показати рекомендації
        print(f"\n🎯 РЕКОМЕНДОВАНІ КОМПОНЕНТИ:")
        print("-"*40)
        
        for module_name, rec in report["integration_recommendations"].items():
            if "primary_component" in rec:
                print(f"• {rec['module_name']}: {rec['primary_component']}")
            else:
                print(f"• {rec['module_name']}: ⚠️ Потрібен ручний пошук")
    
    def get_priority(self, stars):
        """Визначити пріоритет інтеграції за кількістю зірок"""
        if stars > 1000:
            return "high"
        elif stars > 500:
            return "medium"
        else:
            return "low"
    
    def get_implementation_notes(self, module_name, component):
        """Отримати нотатки по імплементації"""
        notes = {
            "text_generation": "Інтегрувати через API клієнт, підтримка локальних та хмарних LLM",
            "text_to_speech": "Налаштувати підтримку української мови, оптимізувати якість голосу",
            "chunking_sync": "Забезпечити точну синхронізацію, word-level timestamps",
            "video_rendering": "Розробити систему анімованих субтитрів, 1080p рендеринг",
            "task_dispatcher": "Створити GUI з чергою завдань, багатопоточність"
        }
        return notes.get(module_name, "Стандартна інтеграція")

async def main():
    """Головна функція"""
    
    searcher = ModuleComponentSearcher()
    
    print("Оберіть режим пошуку:")
    print("1. Пошук всіх модулів")
    print("2. Пошук конкретного модуля")
    
    # Для автоматичного запуску - пошук всіх модулів
    results = await searcher.search_all_modules()
    
    return results

if __name__ == "__main__":
    asyncio.run(main())
