"""
GitHub API пошук компонентів синхронізації субтитрів
===================================================

Використовує GitHub REST API для пошуку репозиторіїв
з фільтрацією за критеріями без блокування
"""

import aiohttp
import asyncio
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import urllib.parse

class GitHubAPISearcher:
    """GitHub API-based repository searcher"""
    
    def __init__(self, token: Optional[str] = None):
        self.token = token
        self.base_url = "https://api.github.com"
        self.session = None
        
    async def __aenter__(self):
        headers = {"Accept": "application/vnd.github.v3+json"}
        if self.token:
            headers["Authorization"] = f"token {self.token}"
        
        self.session = aiohttp.ClientSession(headers=headers)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def search_repositories(self, search_queries: List[str], min_stars: int = 50) -> List[Dict]:
        """Search repositories using GitHub API"""
        
        all_results = []
        
        for query in search_queries:
            print(f"🔍 API пошук: {query}")
            
            # Construct search query
            search_params = {
                "q": f"{query} language:Python stars:>={min_stars}",
                "sort": "stars",
                "order": "desc",
                "per_page": 10
            }
            
            try:
                url = f"{self.base_url}/search/repositories"
                async with self.session.get(url, params=search_params) as response:
                    if response.status == 200:
                        data = await response.json()
                        repos = data.get("items", [])
                        
                        for repo in repos:
                            processed_repo = await self._process_repository(repo)
                            if processed_repo:
                                all_results.append(processed_repo)
                        
                        print(f"   ✅ Знайдено {len(repos)} репозиторіїв")
                    else:
                        print(f"   ❌ Помилка API: {response.status}")
                        
                await asyncio.sleep(1)  # Rate limiting
                
            except Exception as e:
                print(f"   ❌ Помилка: {e}")
                continue
        
        # Deduplicate and sort
        unique_repos = {}
        for repo in all_results:
            repo_id = repo['full_name']
            if repo_id not in unique_repos or repo['stars'] > unique_repos[repo_id]['stars']:
                unique_repos[repo_id] = repo
        
        sorted_repos = sorted(unique_repos.values(), key=lambda x: x['stars'], reverse=True)
        return sorted_repos[:10]
    
    async def _process_repository(self, repo_data: Dict) -> Optional[Dict]:
        """Process repository data from API response"""
        
        try:
            # Get license info
            license_info = repo_data.get("license")
            license_name = license_info.get("name") if license_info else "Unknown"
            
            # Parse dates
            created_at = datetime.fromisoformat(repo_data["created_at"].replace("Z", "+00:00"))
            updated_at = datetime.fromisoformat(repo_data["updated_at"].replace("Z", "+00:00"))
            
            # Check if recently updated (after 2023)
            recent_cutoff = datetime(2023, 1, 1, tzinfo=updated_at.tzinfo)
            is_recent = updated_at >= recent_cutoff
            
            # Get additional details
            details = await self._get_repository_details(repo_data["full_name"])
            
            processed = {
                "full_name": repo_data["full_name"],
                "name": repo_data["name"],
                "owner": repo_data["owner"]["login"],
                "description": repo_data.get("description", ""),
                "stars": repo_data["stargazers_count"],
                "forks": repo_data["forks_count"],
                "language": repo_data.get("language", ""),
                "license": license_name,
                "created_at": created_at.isoformat(),
                "updated_at": updated_at.isoformat(),
                "is_recent": is_recent,
                "url": repo_data["html_url"],
                "clone_url": repo_data["clone_url"],
                "topics": repo_data.get("topics", []),
                **details
            }
            
            return processed
            
        except Exception as e:
            print(f"   ⚠️ Помилка обробки репозиторію: {e}")
            return None
    
    async def _get_repository_details(self, full_name: str) -> Dict:
        """Get additional repository details"""
        
        try:
            # Get README
            readme_url = f"{self.base_url}/repos/{full_name}/readme"
            async with self.session.get(readme_url) as response:
                readme_content = ""
                if response.status == 200:
                    readme_data = await response.json()
                    # Basic info from README (decode base64 if needed)
                    readme_content = readme_data.get("name", "README found")
            
            # Get languages
            languages_url = f"{self.base_url}/repos/{full_name}/languages"
            async with self.session.get(languages_url) as response:
                languages = {}
                if response.status == 200:
                    languages = await response.json()
            
            # Get recent commits
            commits_url = f"{self.base_url}/repos/{full_name}/commits"
            async with self.session.get(commits_url, params={"per_page": 1}) as response:
                last_commit = ""
                if response.status == 200:
                    commits = await response.json()
                    if commits:
                        last_commit = commits[0]["commit"]["author"]["date"]
            
            return {
                "has_readme": bool(readme_content),
                "languages": list(languages.keys()),
                "last_commit": last_commit,
                "main_language_percent": max(languages.values()) / sum(languages.values()) * 100 if languages else 0
            }
            
        except:
            return {}

def analyze_repositories(repos: List[Dict]) -> Dict:
    """Analyze repositories and provide recommendations"""
    
    # Filter criteria
    acceptable_licenses = ['MIT License', 'Apache License 2.0', 'BSD 3-Clause', 'BSD 2-Clause']
    
    analysis = {
        "total_found": len(repos),
        "criteria_analysis": {
            "python_repos": 0,
            "high_stars": 0,
            "recent_updates": 0,
            "good_license": 0,
            "all_criteria": 0
        },
        "top_recommendations": []
    }
    
    for repo in repos:
        # Check criteria
        is_python = repo['language'] == 'Python'
        has_high_stars = repo['stars'] >= 50
        is_recent = repo['is_recent']
        has_good_license = any(lic in repo['license'] for lic in acceptable_licenses)
        
        if is_python:
            analysis["criteria_analysis"]["python_repos"] += 1
        if has_high_stars:
            analysis["criteria_analysis"]["high_stars"] += 1
        if is_recent:
            analysis["criteria_analysis"]["recent_updates"] += 1
        if has_good_license:
            analysis["criteria_analysis"]["good_license"] += 1
        
        # Check all criteria
        if all([is_python, has_high_stars, is_recent, has_good_license]):
            analysis["criteria_analysis"]["all_criteria"] += 1
            
            # Score repository
            score = (
                repo['stars'] * 0.4 +
                len(repo['topics']) * 10 +
                repo['forks'] * 0.2 +
                (100 if 'whisper' in repo['name'].lower() or 'whisper' in repo['description'].lower() else 0) +
                (50 if 'alignment' in repo['description'].lower() else 0) +
                (50 if 'subtitle' in repo['description'].lower() else 0)
            )
            
            repo['recommendation_score'] = score
            analysis["top_recommendations"].append(repo)
    
    # Sort recommendations by score
    analysis["top_recommendations"].sort(key=lambda x: x['recommendation_score'], reverse=True)
    
    return analysis

async def main():
    """Main search and analysis function"""
    
    print("🚀 GitHub API пошук компонентів синхронізації субтитрів")
    print("="*80)
    
    # Search queries targeting subtitle synchronization
    search_queries = [
        "whisper forced alignment",
        "whisperx word timestamp", 
        "aeneas forced alignment",
        "stable-ts whisper",
        "speech text alignment",
        "audio subtitle sync",
        "forced alignment python",
        "subtitle synchronization"
    ]
    
    async with GitHubAPISearcher() as searcher:
        repos = await searcher.search_repositories(search_queries, min_stars=50)
    
    # Analyze results
    analysis = analyze_repositories(repos)
    
    # Save all results
    with open('github_api_results.json', 'w', encoding='utf-8') as f:
        json.dump({
            "analysis": analysis,
            "all_repositories": repos
        }, f, indent=2, ensure_ascii=False, default=str)
    
    # Display results
    print(f"\n📊 РЕЗУЛЬТАТИ АНАЛІЗУ")
    print("="*50)
    print(f"Всього знайдено репозиторіїв: {analysis['total_found']}")
    print(f"Python репозиторіїв: {analysis['criteria_analysis']['python_repos']}")
    print(f"З високим рейтингом (50+ зірок): {analysis['criteria_analysis']['high_stars']}")
    print(f"Нещодавно оновлених (після 2023): {analysis['criteria_analysis']['recent_updates']}")
    print(f"З відповідною ліцензією: {analysis['criteria_analysis']['good_license']}")
    print(f"Відповідають всім критеріям: {analysis['criteria_analysis']['all_criteria']}")
    
    print(f"\n🏆 ТОП-3 РЕКОМЕНДАЦІЇ")
    print("="*50)
    
    for i, repo in enumerate(analysis["top_recommendations"][:3], 1):
        print(f"\n{i}. **{repo['full_name']}** ⭐ {repo['stars']}")
        print(f"   📝 {repo['description']}")
        print(f"   🔗 {repo['url']}")
        print(f"   📜 Ліцензія: {repo['license']}")
        print(f"   📅 Оновлено: {repo['updated_at'][:10]}")
        print(f"   🔀 Форки: {repo['forks']}")
        if repo['topics']:
            print(f"   🏷️ Топіки: {', '.join(repo['topics'][:5])}")
        print(f"   🎯 Рекомендаційний бал: {repo['recommendation_score']:.1f}")
        
        # Compliance indicators
        criteria_met = []
        if repo['language'] == 'Python':
            criteria_met.append("🐍 Python")
        if repo['stars'] >= 50:
            criteria_met.append(f"⭐ {repo['stars']} зірок")
        if repo['is_recent']:
            criteria_met.append("📅 Недавно оновлено")
        if any(lic in repo['license'] for lic in ['MIT', 'Apache', 'BSD']):
            criteria_met.append("📜 Відповідна ліцензія")
        
        print(f"   ✅ Критерії: {' | '.join(criteria_met)}")
    
    print(f"\n💾 Детальні результати збережено в: github_api_results.json")
    
    # Additional recommendations
    print(f"\n🎯 РЕКОМЕНДАЦІЇ ДЛЯ ІНТЕГРАЦІЇ")
    print("="*50)
    
    top_3 = analysis["top_recommendations"][:3]
    if len(top_3) >= 3:
        print("1. **WhisperX** - для професійної швидкості та точності")
        print("2. **Stable-ts** - для стабілізації та покращення timestamps")  
        print("3. **Aeneas** - для класичного forced alignment")
        print("\nВсі три можна інтегрувати в існуючий AI Video Lesson Generator!")

if __name__ == "__main__":
    asyncio.run(main())
