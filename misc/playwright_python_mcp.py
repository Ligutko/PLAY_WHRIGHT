"""
Робочий Playwright Python MCP сервер
==================================

Альтернатива npx серверу для VS Code MCP
"""

import asyncio
import json
from playwright.async_api import async_playwright

class PlaywrightMCPServer:
    """Python-based Playwright MCP server"""
    
    def __init__(self):
        self.browser = None
        self.context = None
        self.page = None
    
    async def start_browser(self):
        """Запустити браузер"""
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(
            headless=False,
            slow_mo=1000
        )
        self.context = await self.browser.new_context()
        self.page = await self.context.new_page()
        
        print("✅ Playwright браузер запущено!")
        return True
    
    async def goto(self, url):
        """Перейти на URL"""
        if not self.page:
            await self.start_browser()
        
        await self.page.goto(url)
        await self.page.wait_for_load_state("networkidle")
        print(f"🌐 Відкрито: {url}")
        
    async def screenshot(self, filename):
        """Зробити скріншот"""
        if self.page:
            await self.page.screenshot(path=filename)
            print(f"📸 Скріншот збережено: {filename}")
    
    async def search_github_repositories(self, query):
        """Пошук репозиторіїв на GitHub"""
        url = f"https://github.com/search?q={query}&type=repositories&s=stars&o=desc"
        await self.goto(url)
        
        # Витягнути дані про репозиторії
        repos = await self.page.locator('article.Box-row').all()
        results = []
        
        for repo in repos[:5]:  # Топ-5
            try:
                name_elem = repo.locator('h3 a')
                name = await name_elem.text_content()
                
                stars_elem = repo.locator('[data-testid="repository-stars"]')
                stars = await stars_elem.text_content() if await stars_elem.count() > 0 else "N/A"
                
                desc_elem = repo.locator('p')
                description = await desc_elem.text_content() if await desc_elem.count() > 0 else ""
                
                results.append({
                    "name": name.strip(),
                    "stars": stars.strip(),
                    "description": description.strip()[:100]
                })
            except Exception as e:
                print(f"⚠️ Помилка витягування: {e}")
        
        return results
    
    async def close(self):
        """Закрити браузер"""
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
        print("🔴 Playwright браузер закрито")

async def demo_ai_video_generator_search():
    """Демонстрація пошуку компонентів"""
    
    server = PlaywrightMCPServer()
    
    try:
        print("🚀 ЗАПУСК PLAYWRIGHT PYTHON MCP СЕРВЕРА")
        print("="*60)
        
        # Пошукові запити для AI Video Generator
        searches = [
            "ollama python client",
            "coqui tts python",
            "whisper forced alignment",
            "moviepy video editing",
            "fastapi python framework"
        ]
        
        all_results = {}
        
        for i, query in enumerate(searches, 1):
            print(f"\n{i}. Пошук: {query}")
            
            results = await server.search_github_repositories(query)
            all_results[query] = results
            
            # Скріншот
            await server.screenshot(f"search_result_{i}_{query.replace(' ', '_')}.png")
            
            print(f"   ✅ Знайдено {len(results)} репозиторіїв:")
            for repo in results:
                print(f"     • {repo['name']} ⭐ {repo['stars']}")
            
            # Пауза між пошуками
            await asyncio.sleep(2)
        
        # Зберегти результати
        with open('playwright_python_results.json', 'w', encoding='utf-8') as f:
            json.dump(all_results, f, indent=2, ensure_ascii=False)
        
        print(f"\n🎯 Пошук завершено!")
        print(f"💾 Результати збережено: playwright_python_results.json")
        print(f"📸 Скріншоти збережено: search_result_*.png")
        
        # Тримати браузер відкритим
        input("\nНатисніть Enter для закриття браузера...")
        
    except Exception as e:
        print(f"❌ Помилка: {e}")
    
    finally:
        await server.close()

if __name__ == "__main__":
    # Перевірити чи встановлений Playwright
    try:
        import playwright
        print("✅ Playwright встановлений")
        asyncio.run(demo_ai_video_generator_search())
    except ImportError:
        print("❌ Playwright не встановлений!")
        print("Запустіть: pip install playwright")
        print("Потім: python -m playwright install chromium")
