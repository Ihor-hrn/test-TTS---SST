#!/usr/bin/env python3
"""
Скрипт перевірки готовності TTS/STT проєкту
Перевіряє наявність всіх файлів, залежностей та структури
"""

import os
import sys
from pathlib import Path
import importlib
import json

def check_file_exists(file_path: str, description: str) -> bool:
    """Перевірка існування файлу"""
    if Path(file_path).exists():
        print(f"✅ {description}: {file_path}")
        return True
    else:
        print(f"❌ {description}: {file_path} - НЕ ЗНАЙДЕНО")
        return False

def check_directory_exists(dir_path: str, description: str) -> bool:
    """Перевірка існування директорії"""
    if Path(dir_path).exists() and Path(dir_path).is_dir():
        print(f"✅ {description}: {dir_path}")
        return True
    else:
        print(f"❌ {description}: {dir_path} - НЕ ЗНАЙДЕНО")
        return False

def check_python_package(package_name: str, description: str) -> bool:
    """Перевірка встановлення Python пакету"""
    try:
        importlib.import_module(package_name)
        print(f"✅ {description}: {package_name}")
        return True
    except (ImportError, TypeError, Exception) as e:
        print(f"❌ {description}: {package_name} - НЕ ВСТАНОВЛЕНО ({type(e).__name__})")
        return False

def main():
    """Головна функція перевірки"""
    print("🔍 ПЕРЕВІРКА ГОТОВНОСТІ TTS/STT ПРОЄКТУ")
    print("=" * 60)
    
    issues = []
    
    # Перевірка основних файлів
    print("\n📄 Перевірка основних файлів:")
    files_to_check = [
        ("tts_script.py", "TTS скрипт"),
        ("stt_script.py", "STT скрипт"),
        ("demo.py", "Демонстраційний скрипт"),
        ("requirements.txt", "Файл залежностей"),
        ("ЗВІТ_ДЗ8.md", "Звіт по завданню"),
        ("ІНСТРУКЦІЇ_ЗАПУСКУ.md", "Інструкції запуску"),

        ("README.md", "README файл"),
        ("check_setup.py", "Скрипт перевірки")
    ]
    
    for file_path, description in files_to_check:
        if not check_file_exists(file_path, description):
            issues.append(f"Відсутній файл: {file_path}")
    
    # Перевірка структури директорій
    print("\n📁 Перевірка структури директорій:")
    directories_to_check = [
        ("data", "Основна директорія даних"),
        ("data/input", "Вхідні файли"),
        ("data/audio", "Аудіо файли"),
        ("data/output", "Вихідні файли")
    ]
    
    for dir_path, description in directories_to_check:
        if not check_directory_exists(dir_path, description):
            issues.append(f"Відсутня директорія: {dir_path}")
    
    # Перевірка вхідних даних
    print("\n📊 Перевірка тестових даних:")
    data_files = [
        ("data/input/sample_texts.csv", "CSV з тестовими текстами"),
        ("data/input/sample_texts.json", "JSON з тестовими текстами")
    ]
    
    for file_path, description in data_files:
        if not check_file_exists(file_path, description):
            issues.append(f"Відсутні тестові дані: {file_path}")
    
    # Перевірка критичних залежностей
    print("\n📦 Перевірка критичних залежностей:")
    critical_packages = [
        ("torch", "PyTorch"),
        ("pandas", "Pandas"),
        ("numpy", "NumPy"),
        ("librosa", "Librosa"),
        ("soundfile", "SoundFile"),
        ("tqdm", "TQDM")
    ]
    
    for package, description in critical_packages:
        if not check_python_package(package, description):
            issues.append(f"Критична залежність: {package}")
    
    # Перевірка опціональних залежностей
    print("\n🔧 Перевірка опціональних залежностей:")
    optional_packages = [
        ("whisper", "OpenAI Whisper"),
        ("transformers", "Transformers"),
        ("jiwer", "JIWER"),
        ("TTS", "Coqui TTS"),
        ("gtts", "Google TTS (українська)")
    ]
    
    optional_missing = []
    for package, description in optional_packages:
        if not check_python_package(package, description):
            optional_missing.append(package)
    
    # Перевірка Python версії
    print(f"\n🐍 Python версія: {sys.version}")
    if sys.version_info < (3, 8):
        issues.append("Python версія < 3.8 (рекомендовано 3.8+)")
        print("⚠️ Рекомендується Python 3.8 або новіший")
    else:
        print("✅ Python версія підходить")
    
    # Оцінка дискового простору
    print("\n💾 Оцінка дискового простору:")
    try:
        import shutil
        total, used, free = shutil.disk_usage(".")
        free_gb = free // (1024**3)
        print(f"📊 Вільного місця: {free_gb} GB")
        
        if free_gb < 3:
            issues.append("Недостатньо дискового простору (потрібно 3+ GB)")
            print("⚠️ Рекомендується мати принаймні 3GB вільного місця")
        else:
            print("✅ Достатньо дискового простору")
    except Exception as e:
        print(f"⚠️ Не вдалося перевірити дисковий простір: {e}")
    
    # Створення звіту
    print("\n📋 ПІДСУМОК ПЕРЕВІРКИ:")
    print("=" * 40)
    
    if not issues:
        print("🎉 ВСЕ ГОТОВО ДО ЗАПУСКУ!")
        print("✅ Всі критичні компоненти знайдено")
        print("✅ Структура проєкту правильна")
        print("✅ Залежності встановлено")
        
        if optional_missing:
            print(f"\n⚠️ Опціональні залежності відсутні: {', '.join(optional_missing)}")
            print("💡 Встановіть їх для повної функціональності:")
            for package in optional_missing:
                if package == "ukrainian_tts":
                    print(f"   pip install git+https://github.com/robinhad/ukrainian-tts.git")
                else:
                    print(f"   pip install {package}")
        
        print(f"\n🚀 Запустіть демонстрацію:")
        print(f"   python demo.py")
        
        return True
        
    else:
        print("❌ ЗНАЙДЕНО ПРОБЛЕМИ:")
        for issue in issues:
            print(f"   • {issue}")
        
        print(f"\n🔧 Рекомендації для вирішення:")
        print(f"   1. Встановіть відсутні залежності: pip install -r requirements.txt")
        print(f"   2. Створіть відсутні директорії командою mkdir або через провідник")
        print(f"   3. Перевірте наявність всіх файлів проєкту")
        
        return False

def create_setup_report():
    """Створення звіту перевірки"""
    report = {
        "timestamp": __import__("time").strftime("%Y-%m-%d %H:%M:%S"),
        "python_version": sys.version,
        "project_ready": False,
        "missing_files": [],
        "missing_dependencies": []
    }
    
    # Тут можна додати логіку збору детальної інформації
    
    with open("setup_check_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print("📄 Звіт перевірки збережено: setup_check_report.json")

if __name__ == "__main__":
    success = main()
    create_setup_report()
    
    if success:
        print(f"\n🎯 Проєкт готовий до здачі!")
        sys.exit(0)
    else:
        print(f"\n⚠️ Потрібні додаткові налаштування")
        sys.exit(1)
