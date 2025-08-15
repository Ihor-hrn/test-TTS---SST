#!/usr/bin/env python3
"""
TTS (Text-to-Speech) Script
Демонструє три варіанти роботи з синтезом мовлення:
1. Простий - генерація одного речення
2. Деталізований - обробка CSV/JSON файлів
3. Мультимовний - різні голоси та мови
"""

import os
import pandas as pd
import json
import torch
import torchaudio
from pathlib import Path
import argparse
from typing import List, Dict, Any
import time

try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False
    print("⚠️ gTTS не знайдено. Встановіть: pip install gtts")

try:
    from TTS.api import TTS as CoquiTTS
    COQUI_TTS_AVAILABLE = True
except ImportError:
    COQUI_TTS_AVAILABLE = False
    print("⚠️ Coqui TTS не знайдено. Встановіть: pip install TTS")


class TTSProcessor:
    """Клас для роботи з TTS моделями"""
    
    def __init__(self):
        self.gtts = None
        self.coqui_tts = None
        self.setup_models()
    
    def setup_models(self):
        """Ініціалізація TTS моделей"""
        print("🔧 Ініціалізація TTS моделей...")
        
        # gTTS (Google Text-to-Speech)
        if GTTS_AVAILABLE:
            try:
                self.gtts = True  # gTTS не потребує попередньої ініціалізації
                print("✅ gTTS ініціалізовано (українська + англійська)")
            except Exception as e:
                print(f"❌ Помилка ініціалізації gTTS: {e}")
        
        # Coqui TTS для англійської
        if COQUI_TTS_AVAILABLE:
            try:
                # Використовуємо легку модель для демонстрації
                self.coqui_tts = CoquiTTS(model_name="tts_models/en/ljspeech/tacotron2-DDC")
                print("✅ Coqui TTS ініціалізовано")
            except Exception as e:
                print(f"❌ Помилка ініціалізації Coqui TTS: {e}")
    
    def synthesize_with_gtts(self, text: str, lang: str = "uk") -> str:
        """Синтез мови через gTTS"""
        if not self.gtts:
            raise ValueError("gTTS не ініціалізовано")
        
        import tempfile
        
        # Створення временного файлу
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
        temp_path = temp_file.name
        temp_file.close()
        
        try:
            # Генерація аудіо через gTTS
            tts = gTTS(text=text, lang=lang, slow=False)
            tts.save(temp_path)
            return temp_path
        except Exception as e:
            print(f"❌ Помилка gTTS: {e}")
            return None
    
    def synthesize_english(self, text: str) -> torch.Tensor:
        """Синтез англійської мови"""
        if not self.coqui_tts:
            raise ValueError("Coqui TTS не ініціалізовано")
        
        # Генерація аудіо
        audio = self.coqui_tts.tts(text)
        return torch.tensor(audio, dtype=torch.float32)
    
    def save_audio(self, audio, output_path: str, sample_rate: int = 22050):
        """Збереження аудіо файлу"""
        if isinstance(audio, str):
            # Це шлях до MP3 файлу від gTTS - конвертуємо в WAV
            self.convert_mp3_to_wav(audio, output_path)
        else:
            # Це torch.Tensor від Coqui TTS
            if audio.dim() == 1:
                audio = audio.unsqueeze(0)
            
            # Нормалізація
            audio = audio / audio.abs().max()
            
            # Збереження
            torchaudio.save(output_path, audio, sample_rate)
            print(f"💾 Збережено: {output_path}")
    
    def convert_mp3_to_wav(self, mp3_path: str, wav_path: str):
        """Конвертація MP3 в WAV через librosa"""
        try:
            import os
            import librosa
            # Завантаження MP3 через librosa
            audio, sr = librosa.load(mp3_path, sr=22050)
            
            # Конвертація в torch tensor
            audio_tensor = torch.tensor(audio, dtype=torch.float32).unsqueeze(0)
            
            # Збереження як WAV
            torchaudio.save(wav_path, audio_tensor, sr)
            
            # Видалення временного MP3
            os.unlink(mp3_path)
            
            print(f"💾 Збережено (конвертовано з MP3): {wav_path}")
        except Exception as e:
            print(f"❌ Помилка конвертації: {e}")


def variant_1_simple():
    """Варіант 1: Простий - генерація одного речення"""
    print("\n🎯 Варіант 1: Простий синтез мовлення")
    print("=" * 50)
    
    processor = TTSProcessor()
    
    # Тестові речення
    texts = {
        "ukrainian": "Привіт, це тест української системи синтезу мовлення!",
        "english": "Hello, this is a test of the English text-to-speech system!"
    }
    
    output_dir = Path("data/audio/simple")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Українська мова через gTTS
    if processor.gtts:
        try:
            print("🇺🇦 Генерація українського мовлення...")
            audio_path = processor.synthesize_with_gtts(texts["ukrainian"], lang="uk")
            if audio_path:
                output_path = output_dir / "simple_ukrainian.wav"
                processor.save_audio(audio_path, str(output_path))
        except Exception as e:
            print(f"❌ Помилка синтезу українського: {e}")
    
    # Англійська мова
    if processor.coqui_tts:
        try:
            print("🇺🇸 Генерація англійського мовлення...")
            audio = processor.synthesize_english(texts["english"])
            output_path = output_dir / "simple_english.wav"
            processor.save_audio(audio, str(output_path))
        except Exception as e:
            print(f"❌ Помилка синтезу англійського: {e}")
    
    print("✅ Простий варіант завершено!")


def variant_2_detailed():
    """Варіант 2: Деталізований - обробка CSV/JSON файлів"""
    print("\n🎯 Варіант 2: Деталізований синтез з файлів")
    print("=" * 50)
    
    processor = TTSProcessor()
    
    # Пошук вхідних файлів
    input_dir = Path("data/input")
    csv_files = list(input_dir.glob("*.csv"))
    json_files = list(input_dir.glob("*.json"))
    
    if not csv_files and not json_files:
        print("⚠️ Файли не знайдено. Створюємо тестовий CSV...")
        create_sample_csv()
        csv_files = list(input_dir.glob("*.csv"))
    
    output_dir = Path("data/audio/detailed")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Обробка CSV файлів
    for csv_file in csv_files:
        print(f"📄 Обробка: {csv_file}")
        try:
            df = pd.read_csv(csv_file)
            
            for idx, row in df.iterrows():
                text = row.get('text', row.get('Text', ''))
                language = row.get('language', row.get('Language', 'ukrainian'))
                
                if not text:
                    continue
                
                # Генерація аудіо
                try:
                    if language.lower() == 'ukrainian' and processor.gtts:
                        audio = processor.synthesize_with_gtts(text, lang="uk")
                        filename = f"{csv_file.stem}_{idx}_uk.wav"
                    elif language.lower() == 'english' and processor.coqui_tts:
                        audio = processor.synthesize_english(text)
                        filename = f"{csv_file.stem}_{idx}_en.wav"
                    else:
                        print(f"⏭️ Пропуск: {text[:50]}... (мова: {language})")
                        continue
                    
                    output_path = output_dir / filename
                    processor.save_audio(audio, str(output_path))
                    
                except Exception as e:
                    print(f"❌ Помилка обробки рядка {idx}: {e}")
                    
        except Exception as e:
            print(f"❌ Помилка читання {csv_file}: {e}")
    
    # Обробка JSON файлів
    for json_file in json_files:
        print(f"📄 Обробка: {json_file}")
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if isinstance(data, list):
                for idx, item in enumerate(data):
                    text = item.get('text', '')
                    language = item.get('language', 'ukrainian')
                    
                    if not text:
                        continue
                    
                    try:
                        if language.lower() == 'ukrainian' and processor.gtts:
                            audio = processor.synthesize_with_gtts(text, lang="uk")
                            filename = f"{json_file.stem}_{idx}_uk.wav"
                        elif language.lower() == 'english' and processor.coqui_tts:
                            audio = processor.synthesize_english(text)
                            filename = f"{json_file.stem}_{idx}_en.wav"
                        else:
                            continue
                        
                        output_path = output_dir / filename
                        processor.save_audio(audio, str(output_path))
                        
                    except Exception as e:
                        print(f"❌ Помилка обробки елемента {idx}: {e}")
                        
        except Exception as e:
            print(f"❌ Помилка читання {json_file}: {e}")
    
    print("✅ Деталізований варіант завершено!")


def variant_3_multilingual():
    """Варіант 3: Мультимовний - різні голоси та мови"""
    print("\n🎯 Варіант 3: Мультимовний синтез")
    print("=" * 50)
    
    processor = TTSProcessor()
    
    output_dir = Path("data/audio/multilingual")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Тестовий текст для різних голосів
    test_text_uk = "Це демонстрація різних голосів української системи синтезу мовлення."
    test_text_en = "This is a demonstration of different voices in text-to-speech synthesis."
    
    # Українська мова через gTTS (різні швидкості для демонстрації)
    if processor.gtts:
        ukrainian_variants = [
            ("normal", False),
            ("slow", True)
        ]
        
        for variant_name, slow_speech in ukrainian_variants:
            try:
                print(f"🎤 Генерація українського варіанту: {variant_name}")
                # Створюємо тимчасовий gTTS об'єкт з потрібними параметрами
                temp_file = f"temp_{variant_name}.mp3"
                tts = gTTS(text=test_text_uk, lang="uk", slow=slow_speech)
                tts.save(temp_file)
                
                output_path = output_dir / f"ukrainian_{variant_name}.wav"
                processor.save_audio(temp_file, str(output_path))
            except Exception as e:
                print(f"❌ Помилка з варіантом {variant_name}: {e}")
    
    # Англійський голос
    if processor.coqui_tts:
        try:
            print("🎤 Генерація англійського голосу")
            audio = processor.synthesize_english(test_text_en)
            output_path = output_dir / "english_ljspeech.wav"
            processor.save_audio(audio, str(output_path))
        except Exception as e:
            print(f"❌ Помилка англійського синтезу: {e}")
    
    # Порівняння швидкості та якості
    performance_test(processor, output_dir)
    
    print("✅ Мультимовний варіант завершено!")


def performance_test(processor: TTSProcessor, output_dir: Path):
    """Тест продуктивності різних моделей"""
    print("\n⏱️ Тест продуктивності...")
    
    test_texts = [
        "Короткий текст для тесту.",
        "Це середній за довжиною текст для перевірки швидкості синтезу мовлення.",
        "Це довгий текст для тестування продуктивності системи синтезу мовлення. Він містить декілька речень і дозволяє оцінити швидкість обробки більших обсягів тексту."
    ]
    
    results = []
    
    for i, text in enumerate(test_texts):
        if processor.gtts:
            start_time = time.time()
            try:
                audio_path = processor.synthesize_with_gtts(text, lang="uk")
                end_time = time.time()
                duration = end_time - start_time
                
                if audio_path:
                    output_path = output_dir / f"performance_test_{i}.wav"
                    processor.save_audio(audio_path, str(output_path))
                    
                    results.append({
                        'text_length': len(text),
                        'synthesis_time': duration,
                        'chars_per_second': len(text) / duration
                    })
                    
                    print(f"📊 Текст {i+1}: {len(text)} символів, {duration:.2f}с, {len(text)/duration:.1f} симв/с")
                
            except Exception as e:
                print(f"❌ Помилка тесту {i+1}: {e}")
    
    if results:
        avg_cps = sum(r['chars_per_second'] for r in results) / len(results)
        print(f"📈 Середня швидкість: {avg_cps:.1f} символів/секунду")


def create_sample_csv():
    """Створення тестового CSV файлу"""
    data = [
        {"text": "Доброго ранку! Як справи?", "language": "ukrainian"},
        {"text": "Це тестове повідомлення українською мовою.", "language": "ukrainian"},
        {"text": "Good morning! How are you?", "language": "english"},
        {"text": "This is a test message in English.", "language": "english"},
        {"text": "Дякую за увагу до нашого проєкту.", "language": "ukrainian"}
    ]
    
    df = pd.DataFrame(data)
    output_path = Path("data/input/sample_texts.csv")
    df.to_csv(output_path, index=False, encoding='utf-8')
    print(f"📄 Створено тестовий файл: {output_path}")


def main():
    """Головна функція"""
    parser = argparse.ArgumentParser(description="TTS Script - Text-to-Speech Demo")
    parser.add_argument(
        "--variant", 
        choices=["1", "2", "3", "all"], 
        default="all",
        help="Виберіть варіант для запуску (1-3) або 'all' для всіх"
    )
    
    args = parser.parse_args()
    
    print("🎵 TTS Script - Демонстрація синтезу мовлення")
    print("=" * 60)
    
    # Перевірка доступності моделей
    if not GTTS_AVAILABLE and not COQUI_TTS_AVAILABLE:
        print("❌ Не знайдено жодної TTS моделі!")
        print("📦 Встановіть залежності:")
        print("   pip install gtts")
        print("   pip install TTS")
        return
    
    # Створення директорій
    Path("data/audio").mkdir(parents=True, exist_ok=True)
    
    # Запуск варіантів
    if args.variant in ["1", "all"]:
        variant_1_simple()
    
    if args.variant in ["2", "all"]:
        variant_2_detailed()
    
    if args.variant in ["3", "all"]:
        variant_3_multilingual()
    
    print("\n🎉 Всі варіанти TTS завершено!")
    print("📁 Результати збережено в директорії: data/audio/")


if __name__ == "__main__":
    main()
