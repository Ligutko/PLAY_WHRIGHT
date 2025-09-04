#!/usr/bin/env python3
"""
🗂️ ПОВНА РЕОРГАНІЗАЦІЯ ПРОЕКТУ AI VIDEO LESSON GENERATOR
Автоматичне створення логічної структури та перенесення файлів
"""

import os
import shutil
from pathlib import Path
from datetime import datetime

class ProjectReorganizer:
    """Клас для реорганізації структури проекту"""
    
    def __init__(self, root_path: str):
        self.root = Path(root_path)
        self.backup_folder = self.root / f"BACKUP_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Логічна структура проекту
        self.project_structure = {
            "🎯 CORE": {
                "folder": "core",
                "description": "Основні модулі системи",
                "files": [
                    "ai_video_lesson_generator_v2.py",  # ГОЛОВНА ПРОГРАМА
                    "bilingual_tts_implementation.py",  # Двомовна TTS
                    "professional_ai_video_generator.py",
                    "professional_ai_video_generator_fixed.py"
                ]
            },
            
            "📚 DOCUMENTATION": {
                "folder": "docs",
                "description": "Документація та звіти",
                "files": [
                    "TTS_ARCHITECTURE_REPORT.md",
                    "VIDEO_CHUNKING_SYSTEM.md", 
                    "BILINGUAL_TTS_FINAL_ANALYSIS.md",
                    "BILINGUAL_TTS_TECHNICAL_REPORT.md",
                    "V2_FEATURES_DOCUMENTATION.md",
                    "FINAL_RESULT_V2.md",
                    "PROFESSIONAL_SOLUTION_REPORT.md",
                    "VIDEO_RENDERING_TECHNICAL_ANALYSIS.md",
                    "AI_Video_Generator_Component_Analysis_Report.md",
                    "CASE_ANALYSIS_ENGLISH_LESSONS.md",
                    "API_SETUP_GUIDE.md",
                    "ROADMAP_MANUAL.md"
                ]
            },
            
            "🧪 WORKSHOPS": {
                "folder": "workshops",
                "description": "TTS тестування та демонстрації",
                "files": [
                    "advanced_tts_workshop.py",
                    "working_tts_workshop.py", 
                    "coqui_tts_workshop.py",
                    "elevenlabs_adaptive_interface_demo.py",
                    "instant_speech_generator.py"
                ]
            },
            
            "🎬 DEMOS": {
                "folder": "demos",
                "description": "Демонстрації та приклади",
                "files": [
                    "bilingual_tts_demo.py",
                    "bilingual_tts_demo_generator.py",
                    "fixed_bilingual_tts_demo.py",
                    "demo_test.py",
                    "simple_tts_demo.wav",
                    "video_rendering_demo.py"
                ]
            },
            
            "📝 TEMPLATES": {
                "folder": "templates",
                "description": "Шаблони уроків та конфігурації",
                "files": [
                    "demo_english_lesson.txt",
                    "test_simple_lesson.txt",
                    "demo_script.txt",
                    "demo_test_lesson.txt"
                ]
            },
            
            "🔧 TOOLS": {
                "folder": "tools",
                "description": "Допоміжні інструменти та скрипти",
                "files": [
                    "bilingual_tts_analyzer.py",
                    "alternative_video_renderer.py",
                    "language_detection_fix.py",
                    "test_improved_algorithm.py"
                ]
            },
            
            "🔍 RESEARCH": {
                "folder": "research",
                "description": "Дослідження та аналіз компонентів",
                "files": [
                    "ai_video_generator_component_search.py",
                    "execute_component_search.py",
                    "integrated_component_search.py",
                    "manual_component_catalog.py",
                    "playwright_component_searcher.py",
                    "huggingface_research.py",
                    "github_api_search.py",
                    "search_text_generation.py",
                    "video_rendering_browser_research.py"
                ]
            },
            
            "⚙️ CONFIG": {
                "folder": "config",
                "description": "Конфігурації та налаштування",
                "files": [
                    "requirements.txt",
                    "requirements_professional_tts.txt",
                    "playwright-mcp-config.json",
                    "playwright-mcp-python-config.json",
                    "bilingual_tts_config.json",
                    "component_search_config.json"
                ]
            },
            
            "📊 DATA": {
                "folder": "data",
                "description": "JSON дані та результати аналізу",
                "files": [
                    "ai_video_generator_component_catalog.json",
                    "ai_video_generator_full_analysis.json",
                    "ai_video_generator_integration_report.json",
                    "ai_video_generator_roadmap.json",
                    "bilingual_tts_analysis.json",
                    "chunking_sync_components.json",
                    "demo_lesson_timeline.json",
                    "demo_project.json",
                    "demo_timestamps.json",
                    "github_api_results.json",
                    "live_demo_results.json",
                    "master_search_plan.json",
                    "subtitle_sync_repositories.json"
                ]
            },
            
            "🎵 AUDIO": {
                "folder": "output/audio",
                "description": "Згенеровані аудіо файли",
                "files": [
                    "generated_audio_170436_info.json",
                    "generated_audio_190138.wav",
                    "generated_audio_190158.wav", 
                    "generated_audio_213323.wav",
                    "generated_audio_213328.wav",
                    "generated_audio_213330.wav",
                    "simple_tts_timestamps.json"
                ]
            },
            
            "🗄️ ARCHIVE": {
                "folder": "archive",
                "description": "Застарілі та непрацюючі файли",
                "files": [
                    "ai_video_lesson_generator.py",  # Стара версія
                    "ai_video_generator_final.py",   # Застаріла
                    "ai_video_generator_fixed.py",  # Старий фікс
                    "coqui_fix.py",
                    "coqui_installer.py",
                    "install_bilingual_tts.bat",
                    "install_bilingual_tts.sh"
                ]
            }
        }
    
    def create_backup(self):
        """Створення резервної копії"""
        print(f"📦 Створення backup в {self.backup_folder}")
        
        if not self.backup_folder.exists():
            self.backup_folder.mkdir()
        
        # Копіюємо всі Python файли та важливі документи
        important_extensions = ['.py', '.md', '.txt', '.json', '.wav', '.mp4']
        
        for file_path in self.root.iterdir():
            if file_path.is_file() and file_path.suffix in important_extensions:
                try:
                    shutil.copy2(file_path, self.backup_folder / file_path.name)
                    print(f"   ✅ {file_path.name}")
                except Exception as e:
                    print(f"   ❌ {file_path.name}: {e}")
    
    def create_directory_structure(self):
        """Створення структури папок"""
        print("📁 Створення структури директорій")
        
        for category, info in self.project_structure.items():
            folder_path = self.root / info["folder"]
            
            if not folder_path.exists():
                folder_path.mkdir(parents=True, exist_ok=True)
                print(f"   ✅ {category}: {info['folder']}/")
            else:
                print(f"   📁 {category}: {info['folder']}/ (існує)")
    
    def move_files_to_structure(self):
        """Переміщення файлів згідно структури"""
        print("🚚 Переміщення файлів по категоріях")
        
        moved_files = set()
        
        for category, info in self.project_structure.items():
            print(f"\n{category} → {info['folder']}/")
            folder_path = self.root / info["folder"]
            
            for filename in info["files"]:
                source_path = self.root / filename
                
                if source_path.exists() and source_path.is_file():
                    target_path = folder_path / filename
                    
                    try:
                        shutil.move(str(source_path), str(target_path))
                        print(f"   ✅ {filename}")
                        moved_files.add(filename)
                    except Exception as e:
                        print(f"   ❌ {filename}: {e}")
                else:
                    print(f"   ⚠️ {filename} (не знайдено)")
        
        return moved_files
    
    def handle_remaining_files(self, moved_files):
        """Обробка файлів що залишилися"""
        print("\n🔍 Обробка файлів що залишилися")
        
        misc_folder = self.root / "misc"
        logs_folder = self.root / "logs" 
        images_folder = self.root / "images"
        
        # Створюємо папки для різного
        for folder in [misc_folder, logs_folder, images_folder]:
            folder.mkdir(exist_ok=True)
        
        for file_path in self.root.iterdir():
            if file_path.is_file() and file_path.name not in moved_files:
                filename = file_path.name
                
                # Логи
                if filename.endswith('.log') or 'log' in filename.lower():
                    target = logs_folder / filename
                    
                # Зображення  
                elif filename.endswith(('.png', '.jpg', '.jpeg', '.gif')):
                    target = images_folder / filename
                    
                # Системні файли (пропускаємо)
                elif filename.startswith('.') or filename in ['__pycache__']:
                    continue
                    
                # Решта в misc
                else:
                    target = misc_folder / filename
                
                try:
                    if 'target' in locals():
                        shutil.move(str(file_path), str(target))
                        print(f"   ✅ {filename} → {target.parent.name}/")
                except Exception as e:
                    print(f"   ❌ {filename}: {e}")
    
    def create_project_readme(self):
        """Створення README з структурою проекту"""
        readme_content = f"""# 🎬 AI Video Lesson Generator
## Проект реорганізовано {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 📂 Структура проекту:

"""
        
        for category, info in self.project_structure.items():
            readme_content += f"### {category}\n"
            readme_content += f"**📁 `{info['folder']}/`** - {info['description']}\n\n"
            
            for filename in info['files']:
                readme_content += f"- `{filename}`\n"
            readme_content += "\n"
        
        readme_content += """
## 🚀 Як запустити:

### Головна програма:
```bash
python core/ai_video_lesson_generator_v2.py
```

### TTS тестування:
```bash  
python workshops/working_tts_workshop.py
```

### Демонстрації:
```bash
python demos/elevenlabs_adaptive_interface_demo.py
```

## 📋 Файли у backup:
Всі оригінальні файли збережено у папці `BACKUP_*`

"""
        
        readme_path = self.root / "README.md"
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        
        print(f"📝 Створено README.md з описом структури")
    
    def run_full_reorganization(self):
        """Запуск повної реорганізації"""
        print("🚀 ПОЧАТОК ПОВНОЇ РЕОРГАНІЗАЦІЇ ПРОЕКТУ")
        print("=" * 60)
        
        # 1. Backup
        self.create_backup()
        print()
        
        # 2. Створення структури
        self.create_directory_structure() 
        print()
        
        # 3. Переміщення файлів
        moved_files = self.move_files_to_structure()
        
        # 4. Обробка що залишилося
        self.handle_remaining_files(moved_files)
        
        # 5. Створення README
        self.create_project_readme()
        
        print("\n🎉 РЕОРГАНІЗАЦІЯ ЗАВЕРШЕНА!")
        print("=" * 60)
        print("✅ Backup створено")
        print("✅ Логічна структура сформована") 
        print("✅ Файли розподілено по категоріях")
        print("✅ README.md створено")
        print(f"✅ Проект готовий до роботи!")

if __name__ == "__main__":
    # Запуск реорганізації
    reorganizer = ProjectReorganizer("C:\\playwright-test")
    reorganizer.run_full_reorganization()
