# 🔍 ДІАГНОСТИКА NODE.JS ТА PLAYWRIGHT MCP

## Команди для перевірки в PowerShell:

```powershell
# 1. Перевірка Node.js
node -v
npm -v
npx -v

# 2. Перевірка глобальних пакетів
npm list -g --depth=0

# 3. Пошук правильного MCP сервера
npm search @modelcontextprotocol

# 4. Встановлення правильного MCP Playwright сервера
npm install -g @modelcontextprotocol/server-playwright

# 5. Перевірка встановлення
npx @modelcontextprotocol/server-playwright --help

# 6. Альтернативний спосіб запуску
npx --yes @modelcontextprotocol/server-playwright

# 7. Оновлення npm (за потреби)
npm install -g npm@latest
```

## 🎯 Проблема в вашому логу:
- `@playwright/mcp@latest` - НЕ ПРАВИЛЬНИЙ пакет!
- Потрібно: `@modelcontextprotocol/server-playwright`
