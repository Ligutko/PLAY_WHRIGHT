"""
Playwright MCP пошук компонентів для AI Video Lesson Generator
=============================================================

Використовуємо Playwright MCP tools для автоматизованого пошуку
GitHub репозиторіїв з обходом API обмежень
"""

import json
import asyncio
from pathlib import Path

class PlaywrightComponentSearcher:
    """Пошук компонентів через Playwright MCP browser automation"""
    
    def __init__(self, config_file="component_search_config.json"):
        self.config_file = config_file
        self.config = self.load_config()
        self.results = {}
    
    def load_config(self):
        """Завантажити конфігурацію пошуку"""
        with open(self.config_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def generate_search_urls(self, module_name):
        """Генерація URL для пошуку конкретного модуля"""
        queries = self.config["component_search_queries"].get(module_name, [])
        urls = []
        
        base_url = self.config["playwright_search_plan"]["base_url"]
        
        for query_info in queries:
            github_search = query_info["github_search"]
            # Формуємо URL для GitHub пошуку
            search_url = f"{base_url}?q={github_search}&type=repositories&s=stars&o=desc"
            urls.append({
                "url": search_url,
                "query": query_info["query"],
                "expected": query_info["expected"]
            })
        
        return urls
    
    def create_playwright_commands(self, module_name):
        """Створити команди для Playwright MCP"""
        
        search_urls = self.generate_search_urls(module_name)
        
        commands = []
        
        for i, url_info in enumerate(search_urls):
            command = f"""
# Пошук {i+1}: {url_info['query']}
# Очікується: {url_info['expected']}
# URL: {url_info['url']}

# Команди для MCP Playwright:
playwright.goto("{url_info['url']}")
playwright.wait_for_load_state("networkidle")
playwright.screenshot("search_{module_name}_{i+1}.png")

# Витягнути інформацію про репозиторії
repositories = playwright.locator('[data-testid="results-list"] .search-title a')
stars = playwright.locator('[data-testid="results-list"] .text-bold')
descriptions = playwright.locator('[data-testid="results-list"] p')

# Зберегти результати для подальшого аналізу
"""
            commands.append(command)
        
        return commands
    
    def save_search_plan(self, module_name):
        """Зберегти план пошуку для модуля"""
        
        search_urls = self.generate_search_urls(module_name)
        commands = self.create_playwright_commands(module_name)
        
        plan = {
            "module": module_name,
            "total_searches": len(search_urls),
            "search_urls": search_urls,
            "playwright_commands": commands,
            "extraction_fields": self.config["playwright_search_plan"]["extraction_fields"]
        }
        
        filename = f"playwright_search_plan_{module_name}.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(plan, f, indent=2, ensure_ascii=False)
        
        print(f"📋 План пошуку для {module_name} збережено в: {filename}")
        return plan
    
    def create_full_search_plan(self):
        """Створити повний план пошуку для всіх модулів"""
        
        modules = list(self.config["component_search_queries"].keys())
        
        print("🚀 СТВОРЕННЯ ПЛАНІВ ПОШУКУ ДЛЯ ВСІХ МОДУЛІВ")
        print("="*60)
        
        all_plans = {}
        
        for module in modules:
            print(f"\n📝 Модуль: {module}")
            plan = self.save_search_plan(module)
            all_plans[module] = plan
            print(f"   🔍 Пошукових запитів: {plan['total_searches']}")
        
        # Зберегти загальний план
        master_plan = {
            "project": "AI Video Lesson Generator",
            "total_modules": len(modules),
            "total_searches": sum(p["total_searches"] for p in all_plans.values()),
            "modules": all_plans,
            "execution_order": modules
        }
        
        with open('master_search_plan.json', 'w', encoding='utf-8') as f:
            json.dump(master_plan, f, indent=2, ensure_ascii=False)
        
        print(f"\n🎯 MASTER ПЛАН збережено в: master_search_plan.json")
        print(f"📊 Загалом модулів: {len(modules)}")
        print(f"🔍 Загалом пошуків: {master_plan['total_searches']}")
        
        return master_plan
    
    def generate_execution_script(self):
        """Генерація скрипту для покрокового виконання"""
        
        script = """#!/usr/bin/env python3
# Автоматичний скрипт виконання пошуку компонентів
# Використовує Playwright MCP tools

import json
import time

def execute_module_search(module_name):
    \"\"\"Виконати пошук для конкретного модуля\"\"\"
    
    print(f"🔍 ВИКОНАННЯ ПОШУКУ: {module_name}")
    print("-"*50)
    
    # Завантажити план пошуку
    with open(f'playwright_search_plan_{module_name}.json', 'r') as f:
        plan = json.load(f)
    
    results = []
    
    for i, url_info in enumerate(plan['search_urls']):
        print(f"   {i+1}. {url_info['query']}")
        print(f"      URL: {url_info['url']}")
        
        # Тут буде виклик Playwright MCP tools
        # playwright_results = execute_playwright_search(url_info['url'])
        # results.append(playwright_results)
        
        # Пауза між запитами
        time.sleep(2)
    
    # Зберегти результати
    output_file = f'{module_name}_search_results.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump({
            'module': module_name,
            'search_completed': True,
            'results': results
        }, f, indent=2, ensure_ascii=False)
    
    print(f"   ✅ Результати збережено в: {output_file}")
    return results

def main():
    \"\"\"Головна функція виконання\"\"\"
    
    # Завантажити master план
    with open('master_search_plan.json', 'r') as f:
        master_plan = json.load(f)
    
    print("🎬 ПОЧАТОК АВТОМАТИЧНОГО ПОШУКУ")
    print("="*50)
    
    for module in master_plan['execution_order']:
        try:
            execute_module_search(module)
            print(f"✅ {module} - завершено")
        except Exception as e:
            print(f"❌ {module} - помилка: {e}")
        
        print()  # Порожній рядок між модулями
    
    print("🎯 ПОШУК ЗАВЕРШЕНО!")

if __name__ == "__main__":
    main()
"""
        
        with open('execute_component_search.py', 'w', encoding='utf-8') as f:
            f.write(script)
        
        print("🚀 Скрипт виконання створено: execute_component_search.py")

def main():
    """Головна функція"""
    
    searcher = PlaywrightComponentSearcher()
    
    print("🎯 AI VIDEO LESSON GENERATOR - PLAYWRIGHT COMPONENT SEARCH")
    print("="*70)
    print("Створюємо плани пошуку для всіх модулів проєкту...")
    print()
    
    # Створити плани пошуку
    master_plan = searcher.create_full_search_plan()
    
    # Створити скрипт виконання
    searcher.generate_execution_script()
    
    print("\n🎬 НАСТУПНІ КРОКИ:")
    print("1. Перевірити згенеровані плани пошуку")
    print("2. Запустити Playwright MCP tools")
    print("3. Виконати пошук по модулях")
    print("4. Проаналізувати результати")
    
    return master_plan

if __name__ == "__main__":
    main()
