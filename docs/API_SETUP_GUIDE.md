# 🔑 API КЛЮЧІ ДЛЯ ПРОФЕСІЙНОГО TTS

Щоб отримати МАКСИМАЛЬНУ якість емоційного TTS, налаштуйте наступні API ключі:

## 1. 🤗 HuggingFace (БЕЗКОШТОВНО)
- Зареєструйтеся на https://huggingface.co/
- Створіть API токен: https://huggingface.co/settings/tokens
- Додайте в змінні середовища:
```bash
set HUGGINGFACE_API_KEY=your_hf_token_here
```

## 2. 🎙️ ElevenLabs (ПРЕМІУМ ЯКІСТЬ)
- Зареєструйтеся на https://elevenlabs.io/
- Отримайте API ключ з Dashboard
- Додайте в змінні середовища:
```bash
set ELEVENLABS_API_KEY=your_elevenlabs_key_here
```

## 3. ☁️ Azure Speech Services (ПРОФЕСІЙНИЙ)
- Створіть акаунт Azure: https://azure.microsoft.com/
- Створіть Speech Service в Azure Portal
- Отримайте ключ та регіон
- Додайте в змінні середовища:
```bash
set AZURE_SPEECH_KEY=your_azure_key_here
set AZURE_SPEECH_REGION=your_region
```

## 4. 🔊 Локальний fallback
Якщо API недоступні, програма використає покращений локальний TTS з:
- Емоційною модуляцією голосу
- Просодічною обробкою
- Автоматичним вибором голосу

## Встановлення бібліотек:
```bash
pip install -r requirements_professional_tts.txt
```

## Запуск професійної програми:
```bash
python professional_ai_video_generator.py
```
