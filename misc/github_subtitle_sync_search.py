"""
Playwright MCP Script для пошуку компонентів синхронізації субтитрів
=====================================================================

Використовує Playwright для автоматизованого пошуку на GitHub
з фільтрацією за критеріями: мова Python, популярність 50+ зірок,
активність після 2023 року, ліцензія MIT або Apache-2.0
"""

import asyncio
import json
import re
from datetime import datetime
from playwright.async_api import async_playwright
from typing import List, Dict, Optional

class GitHubSearcher:
    """Playwright-based GitHub repository searcher"""
    
    def __init__(self, headless: bool = False):
        self.headless = headless
        self.results = []
        
    async def search_repositories(self, search_terms: List[str], min_stars: int = 50) -> List[Dict]:
        """Search GitHub repositories with specified criteria"""
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            )
            page = await context.new_page()
            
            all_results = []
            
            for term in search_terms:
                print(f"🔍 Шукаємо: {term}")
                results = await self._search_single_term(page, term, min_stars)
                all_results.extend(results)
                await asyncio.sleep(2)  # Rate limiting
            
            await browser.close()
            
            # Deduplicate and sort by stars
            unique_results = {}
            for repo in all_results:
                repo_id = f"{repo['owner']}/{repo['name']}"
                if repo_id not in unique_results or repo['stars'] > unique_results[repo_id]['stars']:
                    unique_results[repo_id] = repo
            
            sorted_results = sorted(unique_results.values(), key=lambda x: x['stars'], reverse=True)
            return sorted_results[:10]  # Top 10 results
    
    async def _search_single_term(self, page, search_term: str, min_stars: int) -> List[Dict]:
        """Search for a single term on GitHub"""
        
        # Construct GitHub search URL with filters
        query = f"{search_term} language:Python stars:>{min_stars}"
        search_url = f"https://github.com/search?q={query}&type=repositories&s=stars&o=desc"
        
        try:
            await page.goto(search_url, wait_until="networkidle")
            await page.wait_for_selector('[data-testid="results-list"]', timeout=10000)
            
            # Extract repository information
            repos = await page.evaluate("""
                () => {
                    const results = [];
                    const repoElements = document.querySelectorAll('[data-testid="results-list"] > div');
                    
                    for (const element of repoElements) {
                        try {
                            const titleElement = element.querySelector('h3 a');
                            if (!titleElement) continue;
                            
                            const fullName = titleElement.href.replace('https://github.com/', '');
                            const [owner, name] = fullName.split('/');
                            
                            const descElement = element.querySelector('p');
                            const description = descElement ? descElement.textContent.trim() : '';
                            
                            const starsElement = element.querySelector('[href$="/stargazers"]');
                            const starsText = starsElement ? starsElement.textContent.trim() : '0';
                            const stars = parseInt(starsText.replace(/[^0-9]/g, '')) || 0;
                            
                            const languageElement = element.querySelector('[itemprop="programmingLanguage"]');
                            const language = languageElement ? languageElement.textContent.trim() : '';
                            
                            const updatedElement = element.querySelector('relative-time');
                            const lastUpdated = updatedElement ? updatedElement.getAttribute('datetime') : '';
                            
                            const topicsElements = element.querySelectorAll('[data-ga-click*="topic"]');
                            const topics = Array.from(topicsElements).map(el => el.textContent.trim());
                            
                            results.push({
                                owner,
                                name,
                                fullName,
                                description,
                                stars,
                                language,
                                lastUpdated,
                                topics,
                                url: titleElement.href
                            });
                        } catch (e) {
                            console.log('Error processing element:', e);
                        }
                    }
                    
                    return results;
                }
            """)
            
            return repos
            
        except Exception as e:
            print(f"❌ Помилка при пошуку '{search_term}': {e}")
            return []
    
    async def get_repository_details(self, repo_url: str) -> Dict:
        """Get detailed repository information including license"""
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            page = await browser.new_page()
            
            try:
                await page.goto(repo_url, wait_until="networkidle")
                
                # Extract detailed information
                details = await page.evaluate("""
                    () => {
                        const result = {};
                        
                        // License
                        const licenseElement = document.querySelector('[data-testid="license-link"]');
                        result.license = licenseElement ? licenseElement.textContent.trim() : 'Unknown';
                        
                        // README content
                        const readmeElement = document.querySelector('#readme article');
                        result.readmePreview = readmeElement ? 
                            readmeElement.textContent.slice(0, 500) + '...' : '';
                        
                        // Languages used
                        const languageBar = document.querySelector('.BorderGrid-row .Layout-sidebar');
                        const languages = [];
                        if (languageBar) {
                            const langElements = languageBar.querySelectorAll('[data-ga-click*="language"]');
                            langElements.forEach(el => {
                                languages.push(el.textContent.trim());
                            });
                        }
                        result.languages = languages;
                        
                        // Recent activity
                        const activityElement = document.querySelector('[data-hovercard-type="commit"]');
                        result.lastCommit = activityElement ? activityElement.getAttribute('datetime') : '';
                        
                        return result;
                    }
                """)
                
                await browser.close()
                return details
                
            except Exception as e:
                print(f"❌ Помилка при отриманні деталей {repo_url}: {e}")
                await browser.close()
                return {}

def filter_by_criteria(repos: List[Dict]) -> List[Dict]:
    """Filter repositories by specified criteria"""
    
    acceptable_licenses = ['MIT', 'Apache-2.0', 'BSD', 'Apache License 2.0']
    recent_cutoff = datetime(2023, 1, 1)
    
    filtered = []
    
    for repo in repos:
        # Check stars (already filtered in search)
        if repo['stars'] < 50:
            continue
            
        # Check language
        if repo['language'].lower() != 'python':
            continue
            
        # Check last updated (if available)
        if repo['lastUpdated']:
            try:
                updated_date = datetime.fromisoformat(repo['lastUpdated'].replace('Z', '+00:00'))
                if updated_date < recent_cutoff:
                    continue
            except:
                pass  # If date parsing fails, include the repo
        
        filtered.append(repo)
    
    return filtered

async def main():
    """Main search function"""
    
    print("🚀 Запуск Playwright MCP пошуку компонентів синхронізації субтитрів")
    print("="*80)
    
    # Search terms focusing on subtitle synchronization
    search_terms = [
        "whisper forced alignment python subtitle",
        "whisperx word timestamp synchronization",
        "aeneas forced alignment subtitle sync",
        "speech text alignment python",
        "audio subtitle synchronization python",
        "stable-ts whisper timestamp",
    ]
    
    searcher = GitHubSearcher(headless=False)  # Set to True for headless mode
    
    # Perform search
    repos = await searcher.search_repositories(search_terms, min_stars=50)
    
    # Filter by criteria
    filtered_repos = filter_by_criteria(repos)
    
    print(f"\n📊 Знайдено {len(repos)} репозиторіїв, відфільтровано: {len(filtered_repos)}")
    
    # Get detailed information for top repositories
    detailed_results = []
    
    for i, repo in enumerate(filtered_repos[:5], 1):  # Top 5
        print(f"\n🔍 Отримання деталей {i}/5: {repo['fullName']}")
        
        details = await searcher.get_repository_details(repo['url'])
        repo.update(details)
        detailed_results.append(repo)
        
        await asyncio.sleep(1)  # Rate limiting
    
    # Save results
    with open('subtitle_sync_repositories.json', 'w', encoding='utf-8') as f:
        json.dump(detailed_results, f, indent=2, ensure_ascii=False, default=str)
    
    # Display results
    print("\n" + "="*80)
    print("🏆 ТОП-3 РЕЗУЛЬТАТИ ДЛЯ СИНХРОНІЗАЦІЇ СУБТИТРІВ")
    print("="*80)
    
    for i, repo in enumerate(detailed_results[:3], 1):
        print(f"\n{i}. **{repo['fullName']}** ⭐ {repo['stars']}")
        print(f"   📝 {repo['description']}")
        print(f"   🔗 {repo['url']}")
        print(f"   📜 Ліцензія: {repo.get('license', 'Unknown')}")
        print(f"   🐍 Мова: {repo['language']}")
        print(f"   📅 Оновлено: {repo['lastUpdated']}")
        if repo.get('topics'):
            print(f"   🏷️  Топіки: {', '.join(repo['topics'][:5])}")
        
        # License compliance check
        license_ok = any(lic in repo.get('license', '') for lic in ['MIT', 'Apache', 'BSD'])
        stars_ok = repo['stars'] >= 50
        python_ok = repo['language'].lower() == 'python'
        
        compliance = "✅" if all([license_ok, stars_ok, python_ok]) else "⚠️"
        print(f"   {compliance} Відповідність критеріям:")
        print(f"      • Зірки >50: {'✅' if stars_ok else '❌'} ({repo['stars']})")
        print(f"      • Python: {'✅' if python_ok else '❌'}")
        print(f"      • Ліцензія MIT/Apache: {'✅' if license_ok else '❌'}")
    
    print(f"\n💾 Детальні результати збережено в: subtitle_sync_repositories.json")

if __name__ == "__main__":
    asyncio.run(main())
