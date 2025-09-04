
# 🎬 PLAYWRIGHT MCP ДЕМОНСТРАЦІЯ - AI VIDEO GENERATOR RESEARCH
# ============================================================

import asyncio
from playwright.async_api import async_playwright

async def run_ai_video_generator_research():
    """Демонстрація автоматизованого пошуку компонентів"""
    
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
        
# ===== ДЕМО 1: Text Generation (LLM) =====

# 1. Відкрити браузер та перейти на GitHub
await playwright.goto("https://github.com/search?q=ollama+python+language%3APython+stars%3A%3E100&type=repositories")
await playwright.wait_for_load_state("networkidle")

# 2. Зробити скріншот для доказу роботи
await playwright.screenshot("demo_search_1_text_generation_(llm).png")

# 3. Витягнути дані про репозиторії
repositories = await playwright.locator('article.Box-row h3 a').all()
stars = await playwright.locator('article.Box-row [data-testid="repository-stars"]').all()

# 4. Показати що знайшли
print(f"🔍 Знайдено репозиторіїв: {len(repositories)}")

# 5. Зберегти результати
results = []
for repo, star in zip(repositories[:5], stars[:5]):
    repo_name = await repo.text_content()
    star_count = await star.text_content()
    results.append({"name": repo_name, "stars": star_count})

print(f"📋 Топ-5 результатів для Text Generation (LLM):")
for r in results:
    print(f"  • {r['name']} - {r['stars']}")

# 6. Пауза перед наступним пошуком
await playwright.wait_for_timeout(2000)

# ===== ДЕМО 2: Text-to-Speech (TTS) =====

# 1. Відкрити браузер та перейти на GitHub
await playwright.goto("https://github.com/search?q=coqui+tts+python&type=repositories")
await playwright.wait_for_load_state("networkidle")

# 2. Зробити скріншот для доказу роботи
await playwright.screenshot("demo_search_2_text-to-speech_(tts).png")

# 3. Витягнути дані про репозиторії
repositories = await playwright.locator('article.Box-row h3 a').all()
stars = await playwright.locator('article.Box-row [data-testid="repository-stars"]').all()

# 4. Показати що знайшли
print(f"🔍 Знайдено репозиторіїв: {len(repositories)}")

# 5. Зберегти результати
results = []
for repo, star in zip(repositories[:5], stars[:5]):
    repo_name = await repo.text_content()
    star_count = await star.text_content()
    results.append({"name": repo_name, "stars": star_count})

print(f"📋 Топ-5 результатів для Text-to-Speech (TTS):")
for r in results:
    print(f"  • {r['name']} - {r['stars']}")

# 6. Пауза перед наступним пошуком
await playwright.wait_for_timeout(2000)

# ===== ДЕМО 3: Audio Synchronization =====

# 1. Відкрити браузер та перейти на GitHub
await playwright.goto("https://github.com/search?q=whisper+forced+alignment&type=repositories")
await playwright.wait_for_load_state("networkidle")

# 2. Зробити скріншот для доказу роботи
await playwright.screenshot("demo_search_3_audio_synchronization.png")

# 3. Витягнути дані про репозиторії
repositories = await playwright.locator('article.Box-row h3 a').all()
stars = await playwright.locator('article.Box-row [data-testid="repository-stars"]').all()

# 4. Показати що знайшли
print(f"🔍 Знайдено репозиторіїв: {len(repositories)}")

# 5. Зберегти результати
results = []
for repo, star in zip(repositories[:5], stars[:5]):
    repo_name = await repo.text_content()
    star_count = await star.text_content()
    results.append({"name": repo_name, "stars": star_count})

print(f"📋 Топ-5 результатів для Audio Synchronization:")
for r in results:
    print(f"  • {r['name']} - {r['stars']}")

# 6. Пауза перед наступним пошуком
await playwright.wait_for_timeout(2000)

# ===== ДЕМО 4: Video Rendering =====

# 1. Відкрити браузер та перейти на GitHub
await playwright.goto("https://github.com/search?q=moviepy+video+editing&type=repositories")
await playwright.wait_for_load_state("networkidle")

# 2. Зробити скріншот для доказу роботи
await playwright.screenshot("demo_search_4_video_rendering.png")

# 3. Витягнути дані про репозиторії
repositories = await playwright.locator('article.Box-row h3 a').all()
stars = await playwright.locator('article.Box-row [data-testid="repository-stars"]').all()

# 4. Показати що знайшли
print(f"🔍 Знайдено репозиторіїв: {len(repositories)}")

# 5. Зберегти результати
results = []
for repo, star in zip(repositories[:5], stars[:5]):
    repo_name = await repo.text_content()
    star_count = await star.text_content()
    results.append({"name": repo_name, "stars": star_count})

print(f"📋 Топ-5 результатів для Video Rendering:")
for r in results:
    print(f"  • {r['name']} - {r['stars']}")

# 6. Пауза перед наступним пошуком
await playwright.wait_for_timeout(2000)

# ===== ДЕМО 5: API Framework =====

# 1. Відкрити браузер та перейти на GitHub
await playwright.goto("https://github.com/search?q=fastapi+python&type=repositories")
await playwright.wait_for_load_state("networkidle")

# 2. Зробити скріншот для доказу роботи
await playwright.screenshot("demo_search_5_api_framework.png")

# 3. Витягнути дані про репозиторії
repositories = await playwright.locator('article.Box-row h3 a').all()
stars = await playwright.locator('article.Box-row [data-testid="repository-stars"]').all()

# 4. Показати що знайшли
print(f"🔍 Знайдено репозиторіїв: {len(repositories)}")

# 5. Зберегти результати
results = []
for repo, star in zip(repositories[:5], stars[:5]):
    repo_name = await repo.text_content()
    star_count = await star.text_content()
    results.append({"name": repo_name, "stars": star_count})

print(f"📋 Топ-5 результатів для API Framework:")
for r in results:
    print(f"  • {r['name']} - {r['stars']}")

# 6. Пауза перед наступним пошуком
await playwright.wait_for_timeout(2000)

        
        print("🎯 Демонстрацію завершено!")
        print("📸 Скріншоти збережено в робочій папці")
        
        # Тримати браузер відкритим для перегляду
        input("Натисніть Enter для закриття браузера...")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(run_ai_video_generator_research())
