@echo off
REM Скрипт встановлення для Windows

echo 🚀 Встановлення двомовної TTS системи...

REM Оновити pip
pip install --upgrade pip

REM Основні залежності
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

REM TTS library
pip install TTS

REM Додаткові бібліотеки
pip install langdetect librosa soundfile numpy

REM Перевірити встановлення
python -c "from TTS.api import TTS; print('✅ TTS успішно встановлена')"
python -c "import torch; print(f'✅ GPU доступність: {torch.cuda.is_available()}')"

echo 🎯 Встановлення завершено!
pause
