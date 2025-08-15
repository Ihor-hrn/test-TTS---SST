#!/usr/bin/env python3
"""
Скрипт для додавання FFmpeg до PATH (тимчасово для поточної сесії)
Запустіть цей скрипт якщо STT не працює через відсутність FFmpeg
"""

import os
import subprocess
import sys

def main():
    print("🔧 ВИПРАВЛЕННЯ FFMPEG PATH")
    print("=" * 40)
    
    # Шлях до FFmpeg
    ffmpeg_path = r"C:\Users\Ігор\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-7.1.1-full_build\bin"
    
    # Перевірка чи існує файл
    ffmpeg_exe = os.path.join(ffmpeg_path, "ffmpeg.exe")
    if not os.path.exists(ffmpeg_exe):
        print(f"❌ FFmpeg не знайдено: {ffmpeg_exe}")
        print("💡 Спробуйте встановити: winget install ffmpeg")
        return
    
    print(f"✅ FFmpeg знайдено: {ffmpeg_exe}")
    
    # Додавання до PATH
    current_path = os.environ.get('PATH', '')
    if ffmpeg_path in current_path:
        print("✅ FFmpeg вже в PATH")
    else:
        os.environ['PATH'] = ffmpeg_path + ";" + current_path
        print("✅ FFmpeg додано до PATH (тимчасово)")
    
    # Перевірка роботи
    try:
        result = subprocess.run(
            ["ffmpeg", "-version"],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            print("✅ FFmpeg працює!")
            return True
        else:
            print("❌ FFmpeg не працює")
            return False
    except Exception as e:
        print(f"❌ Помилка: {e}")
        return False

if __name__ == "__main__":
    if main():
        print("\n🎉 Тепер можна запустити: python stt_script.py --variant 1")
    else:
        print("\n⚠️ Потрібно перезапустити термінал або встановити FFmpeg")
