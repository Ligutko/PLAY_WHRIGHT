#!/bin/bash
# Скрипт встановлення для двомовної TTS системи

echo "🚀 Встановлення двомовної TTS системи..."

# Оновити pip
pip install --upgrade pip

# Основні залежності
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# TTS library
pip install TTS

# Додаткові бібліотеки
pip install langdetect librosa soundfile numpy

# Перевірити встановлення
python -c "from TTS.api import TTS; print('✅ TTS успішно встановлена')"
python -c "import torch; print(f'✅ GPU доступність: {torch.cuda.is_available()}')"

echo "🎯 Встановлення завершено!"
