#!/usr/bin/env python3
"""
Демонстраційний скрипт для TTS та STT систем
Автоматично запускає всі варіанти і створює звіт
"""

import subprocess
import sys
import time
from pathlib import Path
import json

def run_command(command: str, description: str) -> bool:
    """Запуск команди з обробкою помилок"""
    print(f"\n🚀 {description}")
    print("=" * 60)
    
    try:
        start_time = time.time()
        result = subprocess.run(
            command, 
            shell=True, 
            capture_output=True, 
            text=True, 
            encoding='utf-8',
            errors='ignore'
        )
        end_time = time.time()
        
        print(f"⏱️ Час виконання: {end_time - start_time:.2f}с")
        
        if result.returncode == 0:
            print("✅ Успішно завершено")
            if result.stdout:
                print("📄 Вивід:")
                print(result.stdout)
            return True
        else:
            print("❌ Помилка виконання")
            if result.stderr:
                print("🚫 Помилки:")
                print(result.stderr)
            return False
            
    except Exception as e:
        print(f"💥 Критична помилка: {e}")
        return False

def check_dependencies():
    """Перевірка залежностей"""
    print("🔍 Перевірка залежностей...")
    
    dependencies = [
        ("torch", "PyTorch"),
        ("pandas", "Pandas"),
        ("numpy", "NumPy"),
        ("librosa", "Librosa"),
        ("soundfile", "SoundFile"),
        ("tqdm", "TQDM")
    ]
    
    missing = []
    
    for package, name in dependencies:
        try:
            __import__(package)
            print(f"✅ {name}")
        except ImportError:
            print(f"❌ {name} - НЕ ЗНАЙДЕНО")
            missing.append(package)
    
    optional_deps = [
        ("whisper", "OpenAI Whisper"),
        ("transformers", "Transformers"),
        ("jiwer", "JIWER"),
        ("TTS", "Coqui TTS")
    ]
    
    print("\n📦 Опціональні залежності:")
    for package, name in optional_deps:
        try:
            __import__(package)
            print(f"✅ {name}")
        except (ImportError, TypeError, Exception) as e:
            print(f"⚠️ {name} - НЕ ЗНАЙДЕНО (опціонально) - {type(e).__name__}")
    
    if missing:
        print(f"\n❌ Критичні залежності відсутні: {', '.join(missing)}")
        print("📥 Встановіть: pip install " + " ".join(missing))
        return False
    
    return True

def create_demo_report():
    """Створення демонстраційного звіту"""
    print("\n📊 Створення демонстраційного звіту...")
    
    report = {
        "demo_info": {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "description": "Автоматична демонстрація TTS та STT систем"
        },
        "files_created": [],
        "directories": []
    }
    
    # Перевірка створених файлів
    data_dir = Path("data")
    
    if data_dir.exists():
        # Аудіо файли
        audio_files = list(data_dir.rglob("*.wav"))
        report["files_created"].extend([str(f) for f in audio_files])
        
        # Результати
        output_files = list(data_dir.rglob("*.json")) + list(data_dir.rglob("*.csv"))
        report["files_created"].extend([str(f) for f in output_files])
        
        # Директорії
        for item in data_dir.rglob("*"):
            if item.is_dir():
                report["directories"].append(str(item))
    
    # Збереження звіту
    report_file = Path("demo_report.json")
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print(f"📄 Звіт збережено: {report_file}")
    
    # Виведення статистики
    print(f"\n📈 Статистика демонстрації:")
    print(f"   Створено файлів: {len(report['files_created'])}")
    print(f"   Створено директорій: {len(report['directories'])}")

def main():
    """Головна функція демонстрації"""
    print("🎭 ДЕМОНСТРАЦІЯ TTS ТА STT СИСТЕМ")
    print("=" * 80)
    print("Цей скрипт автоматично запустить всі варіанти TTS та STT")
    print("і створить комплексну демонстрацію можливостей системи.")
    print("=" * 80)
    
    # Перевірка залежностей
    if not check_dependencies():
        print("\n❌ Неможливо продовжити без критичних залежностей")
        sys.exit(1)
    
    # Створення структури
    success = run_command(
        "python setup_directories.py",
        "Створення структури проєкту"
    )
    
    if not success:
        print("❌ Не вдалося створити структуру проєкту")
        return
    
    # Демонстрація TTS
    print("\n" + "🎵" * 20 + " TTS ДЕМОНСТРАЦІЯ " + "🎵" * 20)
    
    tts_success = run_command(
        "python tts_script.py --variant all",
        "Запуск повної демонстрації TTS"
    )
    
    if not tts_success:
        print("⚠️ TTS демонстрація завершилася з помилками")
    
    # Демонстрація STT  
    print("\n" + "🎤" * 20 + " STT ДЕМОНСТРАЦІЯ " + "🎤" * 20)
    
    stt_success = run_command(
        "python stt_script.py --variant all", 
        "Запуск повної демонстрації STT"
    )
    
    if not stt_success:
        print("⚠️ STT демонстрація завершилася з помилками")
    
    # Створення звіту
    create_demo_report()
    
    # Фінальний звіт
    print("\n" + "🎉" * 20 + " ДЕМОНСТРАЦІЯ ЗАВЕРШЕНА " + "🎉" * 20)
    
    if tts_success and stt_success:
        print("✅ Всі компоненти працюють успішно!")
    elif tts_success or stt_success:
        print("⚠️ Деякі компоненти працюють з обмеженнями")
    else:
        print("❌ Виявлено серйозні проблеми з компонентами")
    
    print("\n📁 Результати демонстрації:")
    print("   TTS аудіо: data/audio/")
    print("   STT результати: data/output/")
    print("   Звіт: demo_report.json")
    
    print("\n📖 Для детального аналізу дивіться:")
    print("   - Файли у data/output/ для результатів STT")
    print("   - Файли у data/audio/ для згенерованого аудіо")
    print("   - demo_report.json для загальної статистики")

if __name__ == "__main__":
    main()
