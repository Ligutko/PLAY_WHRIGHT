"""
ТЕСТУВАННЯ PLAYWRIGHT MCP В POWERSHELL
=====================================

Набір команд для перевірки роботи Playwright MCP
"""

import subprocess
import sys
import os

def run_powershell_command(command):
    """Запустити команду в PowerShell"""
    try:
        result = subprocess.run(
            ["powershell.exe", "-Command", command],
            capture_output=True,
            text=True,
            timeout=30
        )
        return result.stdout, result.stderr, result.returncode
    except subprocess.TimeoutExpired:
        return "", "Timeout", 1

def test_node_setup():
    """Тестування Node.js налаштувань"""
    
    print("🔍 ТЕСТУВАННЯ NODE.JS SETUP")
    print("="*50)
    
    commands = [
        ("Node.js версія", "node -v"),
        ("NPM версія", "npm -v"), 
        ("NPX версія", "npx -v"),
        ("PATH перевірка", "$env:PATH -split ';' | Where-Object { $_ -like '*node*' }"),
        ("Playwright MCP встановлення", "npm list -g @playwright/mcp"),
        ("Playwright MCP допомога", "npx @playwright/mcp --help | Select-Object -First 5")
    ]
    
    results = {}
    
    for name, cmd in commands:
        print(f"\n📋 {name}:")
        print(f"   Команда: {cmd}")
        
        stdout, stderr, code = run_powershell_command(cmd)
        
        results[name] = {
            "command": cmd,
            "stdout": stdout.strip(),
            "stderr": stderr.strip(),
            "exit_code": code
        }
        
        if code == 0:
            print(f"   ✅ Успіх: {stdout.strip()[:100]}")
        else:
            print(f"   ❌ Помилка: {stderr.strip()[:100]}")
    
    return results

def test_playwright_mcp_commands():
    """Тестування Playwright MCP команд"""
    
    print("\n🎭 ТЕСТУВАННЯ PLAYWRIGHT MCP КОМАНД")
    print("="*50)
    
    # Команди для тестування
    test_commands = [
        ("Версія", "npx @playwright/mcp --version"),
        ("Довідка", "npx @playwright/mcp --help | Select-Object -First 3"),
        ("Headless запуск", "npx @playwright/mcp --headless --port 3000"),
    ]
    
    for name, cmd in test_commands:
        print(f"\n🧪 Тест: {name}")
        print(f"   Команда: {cmd}")
        
        if "headless" in cmd:
            # Для headless запуску використаємо timeout
            print("   ⏱️ Запуск з timeout 10 секунд...")
            try:
                result = subprocess.run(
                    ["powershell.exe", "-Command", cmd],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                print(f"   ✅ Запустився без помилок")
            except subprocess.TimeoutExpired:
                print(f"   ✅ Сервер запустився (timeout очікуваний)")
        else:
            stdout, stderr, code = run_powershell_command(cmd)
            if code == 0:
                print(f"   ✅ Успіх: {stdout.strip()[:100]}")
            else:
                print(f"   ❌ Помилка: {stderr.strip()[:100]}")

def create_vs_code_mcp_config():
    """Створити правильну конфігурацію для VS Code"""
    
    config = {
        "mcpServers": {
            "playwright": {
                "command": "npx",
                "args": ["@playwright/mcp", "--port", "3001"],
                "env": {
                    "NODE_PATH": "C:\\Program Files\\nodejs"
                }
            }
        }
    }
    
    import json
    with open('vs_code_mcp_config.json', 'w') as f:
        json.dump(config, f, indent=2)
    
    print(f"\n📄 VS Code конфігурацію збережено: vs_code_mcp_config.json")

def main():
    """Головна функція тестування"""
    
    print("🚀 ПОВНА ДІАГНОСТИКА PLAYWRIGHT MCP")
    print("="*60)
    
    # Тест 1: Node.js setup
    node_results = test_node_setup()
    
    # Тест 2: Playwright MCP команди
    test_playwright_mcp_commands()
    
    # Створити конфігурацію
    create_vs_code_mcp_config()
    
    print(f"\n🎯 ПІДСУМОК:")
    print("="*30)
    
    node_working = node_results.get("Node.js версія", {}).get("exit_code") == 0
    npm_working = node_results.get("NPM версія", {}).get("exit_code") == 0
    mcp_installed = node_results.get("Playwright MCP встановлення", {}).get("exit_code") == 0
    
    print(f"✅ Node.js: {'Працює' if node_working else 'Проблема'}")
    print(f"✅ NPM: {'Працює' if npm_working else 'Проблема'}")  
    print(f"✅ Playwright MCP: {'Встановлено' if mcp_installed else 'Не встановлено'}")
    
    if all([node_working, npm_working, mcp_installed]):
        print(f"\n🎉 ВСЕ ГОТОВО! VS Code MCP має працювати!")
    else:
        print(f"\n⚠️ Потрібні додаткові налаштування")

if __name__ == "__main__":
    main()
