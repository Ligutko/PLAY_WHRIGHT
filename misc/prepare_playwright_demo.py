"""
Демонстрація роботи Playwright MCP Browser Automation
===================================================

Показуємо реальне відкриття браузера та автоматизований пошук
"""

import json
import asyncio
from pathlib import Path

class PlaywrightMCPDemo:
    """Демонстрація реальної роботи Playwright MCP"""
    
    def __init__(self):
        self.demo_urls = [
            "https://github.com/search?q=ollama+python+language%3APython+stars%3A%3E100&type=repositories",
            "https://github.com/search?q=coqui+tts+python&type=repositories",
            "https://github.com/search?q=whisper+forced+alignment&type=repositories",
            "https://github.com/search?q=moviepy+video+editing&type=repositories",
            "https://github.com/search?q=fastapi+python&type=repositories"
        ]
        
        self.search_targets = [
            "Text Generation (LLM)",
            "Text-to-Speech (TTS)", 
            "Audio Synchronization",
            "Video Rendering",
            "API Framework"
        ]
    
    def create_playwright_commands(self):
        """Створити команди для демонстрації Playwright MCP"""
        
        commands = []
        
        for i, (url, target) in enumerate(zip(self.demo_urls, self.search_targets), 1):
            command = f"""
# ===== ДЕМО {i}: {target} =====

# 1. Відкрити браузер та перейти на GitHub
await playwright.goto("{url}")
await playwright.wait_for_load_state("networkidle")

# 2. Зробити скріншот для доказу роботи
await playwright.screenshot("demo_search_{i}_{target.lower().replace(' ', '_')}.png")

# 3. Витягнути дані про репозиторії
repositories = await playwright.locator('article.Box-row h3 a').all()
stars = await playwright.locator('article.Box-row [data-testid="repository-stars"]').all()

# 4. Показати що знайшли
print(f"🔍 Знайдено репозиторіїв: {{len(repositories)}}")

# 5. Зберегти результати
results = []
for repo, star in zip(repositories[:5], stars[:5]):
    repo_name = await repo.text_content()
    star_count = await star.text_content()
    results.append({{"name": repo_name, "stars": star_count}})

print(f"📋 Топ-5 результатів для {target}:")
for r in results:
    print(f"  • {{r['name']}} - {{r['stars']}}")

# 6. Пауза перед наступним пошуком
await playwright.wait_for_timeout(2000)
"""
            commands.append(command)
        
        return commands
    
    def save_demo_script(self):
        """Зберегти скрипт демонстрації"""
        
        commands = self.create_playwright_commands()
        
        script = f"""
# 🎬 PLAYWRIGHT MCP ДЕМОНСТРАЦІЯ - AI VIDEO GENERATOR RESEARCH
# ============================================================

import asyncio
from playwright.async_api import async_playwright

async def run_ai_video_generator_research():
    \"\"\"Демонстрація автоматизованого пошуку компонентів\"\"\"
    
    print("🚀 ЗАПУСК PLAYWRIGHT MCP АВТОМАТИЗАЦІЇ")
    print("="*60)
    
    # Запустити браузер
    async with async_playwright() as p:
        print("🌐 Відкриваємо браузер...")
        browser = await p.chromium.launch(headless=False, slow_mo=1000)
        context = await browser.new_context()
        page = await context.new_page()
        
        print("✅ Браузер відкрито! Починаємо автоматизований пошук...")
        print()
        
        # Демонстраційні пошуки
        {''.join(commands)}
        
        print("🎯 Демонстрацію завершено!")
        print("📸 Скріншоти збережено в робочій папці")
        
        # Тримати браузер відкритим для перегляду
        input("Натисніть Enter для закриття браузера...")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(run_ai_video_generator_research())
"""
        
        with open('playwright_mcp_live_demo.py', 'w', encoding='utf-8') as f:
            f.write(script)
        
        print("🎬 Демо-скрипт створено: playwright_mcp_live_demo.py")
        
        return script

def main():
    """Створити та підготувати демонстрацію"""
    
    print("🎭 ПІДГОТОВКА LIVE ДЕМОНСТРАЦІЇ PLAYWRIGHT MCP")
    print("="*60)
    
    demo = PlaywrightMCPDemo()
    
    # Створити демо-скрипт
    script = demo.save_demo_script()
    
    print("📋 Що буде показано:")
    print("  1. Автоматичне відкриття браузера")
    print("  2. Навігація по GitHub пошуку")
    print("  3. Витягування даних про репозиторії")
    print("  4. Створення скріншотів як доказ роботи")
    print("  5. Збір результатів пошуку")
    
    print()
    print("🚀 Готово до демонстрації!")
    print("   Запустіть: python playwright_mcp_live_demo.py")
    
    return demo

if __name__ == "__main__":
    main()
