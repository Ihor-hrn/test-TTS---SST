# 🎵🎤 TTS & STT Проєкт - Домашнє завдання №8

Цей проєкт демонструє роботу з моделями синтезу мовлення (TTS) та розпізнавання мовлення (STT) з використанням відкритих AI-технологій.

## 🚀 Швидкий старт

```bash
# 1. Встановіть залежності
pip install -r requirements.txt

# 2. Перевірте готовність проєкту
python check_setup.py

# 3. Запустіть повну демонстрацію
python demo.py
```

## 📁 Структура проєкту

```
ДЗ 8/
├── 🎵 tts_script.py           # TTS скрипт (3 варіанти)
├── 🎤 stt_script.py           # STT скрипт (3 варіанти)
├── 🎭 demo.py                 # Автоматична демонстрація
├── 🔍 check_setup.py          # Перевірка готовності
├── 📓 TTS_STT_Demo.ipynb      # Jupyter Notebook
├── 📋 requirements.txt        # Залежності проєкту
├── 📊 ЗВІТ_ДЗ8.md             # Детальний звіт
├── 📖 ІНСТРУКЦІЇ_ЗАПУСКУ.md   # Повні інструкції
└── data/
    ├── input/                 # Вхідні CSV/JSON файли
    ├── audio/                 # Згенеровані аудіофайли
    └── output/                # Результати транскрипції
```

## 🎯 Основні можливості

### 🎵 TTS (Text-to-Speech):
- **Ukrainian TTS** (robinhad) - 3 голоси української мови
- **Coqui TTS** - англійська мова
- **Варіанти**: Простий → Масовий → Мультимовний

### 🎤 STT (Speech-to-Text):
- **OpenAI Whisper** - високоточне розпізнавання
- **Transformers ASR** - альтернативна модель
- **Варіанти**: Простий → Масовий → WER оцінка

## 🔧 Використані технології

- **Ukrainian TTS** (robinhad/ukrainian-tts) - основна для української мови
- **OpenAI Whisper** - розпізнавання мовлення
- **Coqui TTS** - англійська TTS
- **jiwer** - оцінка якості (WER метрики)
- **PyTorch, Librosa, Pandas** - базові інструменти

## 🎨 Демонстрація

### Автоматичний запуск:
```bash
python demo.py  # Запускає всі варіанти TTS + STT
```

### Окремі варіанти:
```bash
# TTS варіанти
python tts_script.py --variant 1  # Простий
python tts_script.py --variant 2  # Деталізований
python tts_script.py --variant 3  # Мультимовний

# STT варіанти
python stt_script.py --variant 1  # Простий
python stt_script.py --variant 2  # Масовий
python stt_script.py --variant 3  # WER оцінка
```

## 📊 Результати

Після запуску буде створено:
- **Аудіофайли**: `data/audio/` (WAV формат)
- **Транскрипції**: `data/output/` (CSV/JSON)
- **Аналіз якості**: WER метрики та порівняння моделей

## 📚 Документація

- 📋 **ЗВІТ_ДЗ8.md** - повний звіт з аналізом та висновками
- 📖 **ІНСТРУКЦІЇ_ЗАПУСКУ.md** - детальні інструкції встановлення
- 📓 **TTS_STT_Demo.ipynb** - інтерактивна демонстрація

## ✅ Перевірка

```bash
python check_setup.py  # Перевірка готовності проєкту
```

## 🎉 STT ПРАЦЮЄ! FFmpeg встановлено

### ✅ **gTTS замінив Ukrainian TTS** - тепер українська мова працює стабільно!
### ✅ **FFmpeg встановлено** - STT готовий до роботи!

**Повна демонстрація:**
```bash
python tts_script.py --variant all  # Українська + Англійська TTS
python stt_script.py --variant all  # Після перезапуску терміналу
```

**🎯 Інтерактивна демонстрація:**
```bash
python -m jupyter notebook TTS_Demo.ipynb  # Швидка генерація TTS в браузері
# або просто:
python -m jupyter notebook  # Відкриє браузер з усіма файлами
```

### Якщо STT не працює - виправлення FFmpeg:
```bash
python fix_ffmpeg_path.py   # Автоматичне виправлення PATH
python stt_script.py --variant 1  # Тестування STT
```

**Або вручну:**
1. Закрийте PowerShell/CMD
2. Відкрийте знову
3. `cd "C:\Users\Ігор\Desktop\Робочий стіл\Навчання\ДЗ 8"`
4. `python stt_script.py --variant 1`

---

*Підготовлено для демонстрації можливостей TTS та STT технологій*  
*Домашнє завдання №8 - Синтез та розпізнавання мовлення*  
*📋 Докладні інструкції: `ВІДОМІ_ПРОБЛЕМИ.md`*
