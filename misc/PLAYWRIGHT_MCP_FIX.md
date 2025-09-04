# 🔧 Інструкція виправлення Playwright MCP

## ❌ Проблема
```
playwright - Error spawn npx ENOENT
```

## 🎯 Причина
Node.js/npm не встановлені на системі, тому VS Code не може запустити `npx @modelcontextprotocol/server-playwright`

## ✅ Рішення по кроках:

### Крок 1: Встановити Node.js
1. Відкрити https://nodejs.org
2. Завантажити LTS версію для Windows
3. Встановити з стандартними налаштуваннями
4. Перезапустити VS Code

### Крок 2: Перевірити встановлення
```powershell
node --version
npm --version
npx --version
```

### Крок 3: Встановити Playwright MCP Server
```powershell
npm install -g @modelcontextprotocol/server-playwright
```

### Крок 4: Альтернативна конфігурація (якщо проблеми)
Замінити в playwright-mcp-config.json:
```json
{
  "mcpServers": {
    "playwright": {
      "command": "python",
      "args": [
        "-m", "playwright_mcp_server"
      ]
    }
  }
}
```

### Крок 5: Python альтернатива
```powershell
pip install playwright-mcp-server
```

## 🎬 Тестування
Після встановлення Node.js, VS Code автоматично перезапустить MCP сервери.

Статус має змінитися на:
- ✅ playwright - Running
- ✅ playwright_test - Running
