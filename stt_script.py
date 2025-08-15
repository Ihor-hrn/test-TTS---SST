#!/usr/bin/env python3
"""
STT (Speech-to-Text) Script
Демонструє три варіанти роботи з розпізнаванням мовлення:
1. Простий - розпізнавання одного аудіофайлу
2. Деталізований - масова обробка аудіофайлів
3. Оцінка якості - WER метрика та аналіз
"""

import os
import pandas as pd
import json
import torch
import torchaudio
import librosa
import soundfile as sf
import numpy as np
from pathlib import Path
import argparse
from typing import List, Dict, Any, Tuple
import time
from tqdm import tqdm

try:
    import whisper
    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False
    print("⚠️ Whisper не знайдено. Встановіть: pip install openai-whisper")

try:
    from transformers import pipeline
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    print("⚠️ Transformers не знайдено. Встановіть: pip install transformers")

try:
    import jiwer
    JIWER_AVAILABLE = True
except ImportError:
    JIWER_AVAILABLE = False
    print("⚠️ jiwer не знайдено. Встановіть: pip install jiwer")


class STTProcessor:
    """Клас для роботи з STT моделями"""
    
    def __init__(self):
        self.whisper_model = None
        self.transformers_asr = None
        self.setup_models()
    
    def setup_models(self):
        """Ініціалізація STT моделей"""
        print("🔧 Ініціалізація STT моделей...")
        
        # Whisper модель
        if WHISPER_AVAILABLE:
            try:
                print("📥 Завантаження Whisper моделі...")
                self.whisper_model = whisper.load_model("base")  # Можна змінити на "small", "medium", "large"
                print("✅ Whisper ініціалізовано")
            except Exception as e:
                print(f"❌ Помилка ініціалізації Whisper: {e}")
        
        # Transformers ASR
        if TRANSFORMERS_AVAILABLE:
            try:
                print("📥 Завантаження Transformers ASR...")
                # Використовуємо multilingual модель
                self.transformers_asr = pipeline(
                    "automatic-speech-recognition",
                    model="openai/whisper-base",
                    torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                    device=0 if torch.cuda.is_available() else -1
                )
                print("✅ Transformers ASR ініціалізовано")
            except Exception as e:
                print(f"❌ Помилка ініціалізації Transformers ASR: {e}")
    
    def preprocess_audio(self, audio_path: str) -> Tuple[np.ndarray, int]:
        """Попередня обробка аудіо"""
        try:
            # Завантаження аудіо
            audio, sr = librosa.load(audio_path, sr=16000)  # Whisper працює з 16kHz
            
            # Нормалізація
            audio = librosa.util.normalize(audio)
            
            return audio, sr
        except Exception as e:
            print(f"❌ Помилка обробки аудіо {audio_path}: {e}")
            return None, None
    
    def transcribe_with_whisper(self, audio_path: str, language: str = None) -> Dict[str, Any]:
        """Розпізнавання з Whisper"""
        if not self.whisper_model:
            raise ValueError("Whisper модель не ініціалізована")
        
        try:
            start_time = time.time()
            
            # Розпізнавання
            result = self.whisper_model.transcribe(
                audio_path, 
                language=language,
                task="transcribe"
            )
            
            end_time = time.time()
            
            return {
                "text": result["text"].strip(),
                "language": result.get("language", "unknown"),
                "confidence": None,  # Whisper не повертає confidence score
                "processing_time": end_time - start_time,
                "model": "whisper"
            }
            
        except Exception as e:
            print(f"❌ Помилка Whisper розпізнавання: {e}")
            return {"text": "", "error": str(e), "model": "whisper"}
    
    def transcribe_with_transformers(self, audio_path: str) -> Dict[str, Any]:
        """Розпізнавання з Transformers"""
        if not self.transformers_asr:
            raise ValueError("Transformers ASR не ініціалізована")
        
        try:
            start_time = time.time()
            
            # Розпізнавання
            result = self.transformers_asr(audio_path)
            
            end_time = time.time()
            
            return {
                "text": result["text"].strip(),
                "language": "auto-detected",
                "confidence": None,
                "processing_time": end_time - start_time,
                "model": "transformers"
            }
            
        except Exception as e:
            print(f"❌ Помилка Transformers розпізнавання: {e}")
            return {"text": "", "error": str(e), "model": "transformers"}
    
    def add_noise_to_audio(self, audio_path: str, output_path: str, noise_level: float = 0.01):
        """Додавання шуму до аудіо для тестування якості"""
        try:
            audio, sr = librosa.load(audio_path, sr=None)
            
            # Додаємо білий шум
            noise = np.random.normal(0, noise_level, audio.shape)
            noisy_audio = audio + noise
            
            # Нормалізація
            noisy_audio = librosa.util.normalize(noisy_audio)
            
            # Збереження
            sf.write(output_path, noisy_audio, sr)
            print(f"🔊 Створено зашумлене аудіо: {output_path}")
            
        except Exception as e:
            print(f"❌ Помилка додавання шуму: {e}")


def variant_1_simple():
    """Варіант 1: Простий - розпізнавання одного аудіофайлу"""
    print("\n🎯 Варіант 1: Просте розпізнавання мовлення")
    print("=" * 50)
    
    processor = STTProcessor()
    
    # Пошук аудіофайлів
    audio_dir = Path("data/audio")
    audio_files = []
    
    for ext in ["*.wav", "*.mp3", "*.flac", "*.m4a"]:
        audio_files.extend(audio_dir.rglob(ext))
    
    if not audio_files:
        print("⚠️ Аудіофайли не знайдено. Спочатку запустіть TTS скрипт для генерації аудіо.")
        return
    
    # Вибираємо перший знайдений файл
    test_file = audio_files[0]
    print(f"🎵 Обробка файлу: {test_file}")
    
    results = []
    
    # Whisper розпізнавання
    if processor.whisper_model:
        print("🤖 Розпізнавання з Whisper...")
        result = processor.transcribe_with_whisper(str(test_file))
        results.append(result)
        print(f"📝 Whisper результат: {result['text']}")
        print(f"⏱️ Час обробки: {result.get('processing_time', 0):.2f}с")
    
    # Transformers розпізнавання
    if processor.transformers_asr:
        print("🤖 Розпізнавання з Transformers...")
        result = processor.transcribe_with_transformers(str(test_file))
        results.append(result)
        print(f"📝 Transformers результат: {result['text']}")
        print(f"⏱️ Час обробки: {result.get('processing_time', 0):.2f}с")
    
    # Збереження результатів
    output_dir = Path("data/output/simple")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    output_file = output_dir / "simple_transcription.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump({
            "source_file": str(test_file),
            "results": results
        }, f, ensure_ascii=False, indent=2)
    
    print(f"💾 Результати збережено: {output_file}")
    print("✅ Простий варіант завершено!")


def variant_2_detailed():
    """Варіант 2: Деталізований - масова обробка аудіофайлів"""
    print("\n🎯 Варіант 2: Масова обробка аудіофайлів")
    print("=" * 50)
    
    processor = STTProcessor()
    
    # Пошук всіх аудіофайлів
    audio_dir = Path("data/audio")
    audio_files = []
    
    for ext in ["*.wav", "*.mp3", "*.flac", "*.m4a"]:
        audio_files.extend(audio_dir.rglob(ext))
    
    if not audio_files:
        print("⚠️ Аудіофайли не знайдено. Спочатку запустіть TTS скрипт.")
        return
    
    print(f"📁 Знайдено {len(audio_files)} аудіофайлів")
    
    results = []
    
    # Обробка кожного файлу
    for audio_file in tqdm(audio_files, desc="Обробка аудіо"):
        file_results = {
            "file": str(audio_file.relative_to(audio_dir)),
            "size_mb": audio_file.stat().st_size / (1024 * 1024),
            "transcriptions": []
        }
        
        # Whisper
        if processor.whisper_model:
            try:
                result = processor.transcribe_with_whisper(str(audio_file))
                file_results["transcriptions"].append(result)
            except Exception as e:
                print(f"❌ Whisper помилка для {audio_file}: {e}")
        
        # Transformers (для порівняння)
        if processor.transformers_asr and len(file_results["transcriptions"]) < 2:
            try:
                result = processor.transcribe_with_transformers(str(audio_file))
                file_results["transcriptions"].append(result)
            except Exception as e:
                print(f"❌ Transformers помилка для {audio_file}: {e}")
        
        results.append(file_results)
    
    # Аналіз результатів
    total_time = sum(
        t.get("processing_time", 0) 
        for r in results 
        for t in r["transcriptions"]
    )
    
    total_files = len(results)
    avg_time = total_time / max(total_files, 1)
    
    print(f"\n📊 Статистика обробки:")
    print(f"   Файлів: {total_files}")
    print(f"   Загальний час: {total_time:.2f}с")
    print(f"   Середній час на файл: {avg_time:.2f}с")
    
    # Збереження у CSV
    output_dir = Path("data/output/detailed")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Формування DataFrame
    csv_data = []
    for result in results:
        for i, transcription in enumerate(result["transcriptions"]):
            csv_data.append({
                "file": result["file"],
                "size_mb": result["size_mb"],
                "model": transcription.get("model", f"model_{i}"),
                "text": transcription.get("text", ""),
                "language": transcription.get("language", "unknown"),
                "processing_time": transcription.get("processing_time", 0),
                "error": transcription.get("error", "")
            })
    
    df = pd.DataFrame(csv_data)
    csv_file = output_dir / "transcriptions.csv"
    df.to_csv(csv_file, index=False, encoding='utf-8')
    
    # Збереження у JSON
    json_file = output_dir / "transcriptions.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"💾 CSV збережено: {csv_file}")
    print(f"💾 JSON збережено: {json_file}")
    print("✅ Деталізований варіант завершено!")


def variant_3_quality_evaluation():
    """Варіант 3: Оцінка якості - WER метрика"""
    print("\n🎯 Варіант 3: Оцінка якості розпізнавання")
    print("=" * 50)
    
    if not JIWER_AVAILABLE:
        print("❌ jiwer не знайдено. Встановіть: pip install jiwer")
        return
    
    processor = STTProcessor()
    
    # Створення тестових даних з різною якістю
    test_data = create_quality_test_data(processor)
    
    if not test_data:
        print("⚠️ Не вдалося створити тестові дані")
        return
    
    results = []
    
    print("🧪 Проведення тестів якості...")
    
    for test_case in test_data:
        print(f"\n🔬 Тест: {test_case['name']}")
        
        # Ground truth
        ground_truth = test_case['ground_truth']
        audio_file = test_case['audio_file']
        
        print(f"📝 Еталонний текст: {ground_truth}")
        
        case_results = {
            "name": test_case['name'],
            "ground_truth": ground_truth,
            "audio_file": str(audio_file),
            "models": []
        }
        
        # Тестування різних моделей
        if processor.whisper_model:
            try:
                transcription = processor.transcribe_with_whisper(str(audio_file))
                predicted = transcription['text']
                
                # Розрахунок WER
                wer = jiwer.wer(ground_truth, predicted)
                cer = jiwer.cer(ground_truth, predicted)  # Character Error Rate
                
                model_result = {
                    "model": "whisper",
                    "predicted": predicted,
                    "wer": wer,
                    "cer": cer,
                    "processing_time": transcription.get('processing_time', 0)
                }
                
                case_results["models"].append(model_result)
                
                print(f"🤖 Whisper: {predicted}")
                print(f"📊 WER: {wer:.3f} ({wer*100:.1f}%)")
                print(f"📊 CER: {cer:.3f} ({cer*100:.1f}%)")
                
            except Exception as e:
                print(f"❌ Whisper помилка: {e}")
        
        if processor.transformers_asr:
            try:
                transcription = processor.transcribe_with_transformers(str(audio_file))
                predicted = transcription['text']
                
                # Розрахунок WER
                wer = jiwer.wer(ground_truth, predicted)
                cer = jiwer.cer(ground_truth, predicted)
                
                model_result = {
                    "model": "transformers",
                    "predicted": predicted,
                    "wer": wer,
                    "cer": cer,
                    "processing_time": transcription.get('processing_time', 0)
                }
                
                case_results["models"].append(model_result)
                
                print(f"🤖 Transformers: {predicted}")
                print(f"📊 WER: {wer:.3f} ({wer*100:.1f}%)")
                print(f"📊 CER: {cer:.3f} ({cer*100:.1f}%)")
                
            except Exception as e:
                print(f"❌ Transformers помилка: {e}")
        
        results.append(case_results)
    
    # Загальна статистика
    print_quality_statistics(results)
    
    # Збереження результатів
    output_dir = Path("data/output/quality")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # JSON з детальними результатами
    json_file = output_dir / "quality_evaluation.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    # CSV зведена таблиця
    csv_data = []
    for result in results:
        for model in result["models"]:
            csv_data.append({
                "test_name": result["name"],
                "model": model["model"],
                "ground_truth": result["ground_truth"],
                "predicted": model["predicted"],
                "wer": model["wer"],
                "cer": model["cer"],
                "processing_time": model["processing_time"]
            })
    
    if csv_data:
        df = pd.DataFrame(csv_data)
        csv_file = output_dir / "quality_summary.csv"
        df.to_csv(csv_file, index=False, encoding='utf-8')
        print(f"💾 CSV збережено: {csv_file}")
    
    print(f"💾 JSON збережено: {json_file}")
    print("✅ Оцінка якості завершена!")


def create_quality_test_data(processor: STTProcessor) -> List[Dict]:
    """Створення тестових даних для оцінки якості"""
    output_dir = Path("data/audio/quality_test")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    test_cases = []
    
    # Пошук існуючих аудіофайлів
    audio_dir = Path("data/audio")
    audio_files = list(audio_dir.rglob("*.wav"))
    
    if not audio_files:
        print("⚠️ Аудіофайли не знайдено для тестування якості")
        return []
    
    # Використовуємо перший файл як базу
    base_file = audio_files[0]
    
    # Визначаємо ground truth (припускаємо, що це український текст)
    ground_truths = {
        "clean": "Привіт, це тест української системи синтезу мовлення!",
        "medium_noise": "Привіт, це тест української системи синтезу мовлення!",
        "high_noise": "Привіт, це тест української системи синтезу мовлення!"
    }
    
    try:
        # Чистий сигнал
        test_cases.append({
            "name": "clean_audio",
            "audio_file": base_file,
            "ground_truth": ground_truths["clean"]
        })
        
        # Середній шум
        medium_noise_file = output_dir / "medium_noise.wav"
        processor.add_noise_to_audio(str(base_file), str(medium_noise_file), 0.02)
        test_cases.append({
            "name": "medium_noise",
            "audio_file": medium_noise_file,
            "ground_truth": ground_truths["medium_noise"]
        })
        
        # Сильний шум
        high_noise_file = output_dir / "high_noise.wav"
        processor.add_noise_to_audio(str(base_file), str(high_noise_file), 0.05)
        test_cases.append({
            "name": "high_noise",
            "audio_file": high_noise_file,
            "ground_truth": ground_truths["high_noise"]
        })
        
    except Exception as e:
        print(f"❌ Помилка створення тестових даних: {e}")
    
    return test_cases


def print_quality_statistics(results: List[Dict]):
    """Виведення статистики якості"""
    print("\n📈 Загальна статистика якості:")
    print("=" * 40)
    
    models = {}
    
    for result in results:
        for model in result["models"]:
            model_name = model["model"]
            if model_name not in models:
                models[model_name] = {"wer": [], "cer": [], "time": []}
            
            models[model_name]["wer"].append(model["wer"])
            models[model_name]["cer"].append(model["cer"])
            models[model_name]["time"].append(model["processing_time"])
    
    for model_name, metrics in models.items():
        if metrics["wer"]:
            avg_wer = sum(metrics["wer"]) / len(metrics["wer"])
            avg_cer = sum(metrics["cer"]) / len(metrics["cer"])
            avg_time = sum(metrics["time"]) / len(metrics["time"])
            
            print(f"\n🤖 {model_name.upper()}:")
            print(f"   Середній WER: {avg_wer:.3f} ({avg_wer*100:.1f}%)")
            print(f"   Середній CER: {avg_cer:.3f} ({avg_cer*100:.1f}%)")
            print(f"   Середній час: {avg_time:.2f}с")


def main():
    """Головна функція"""
    parser = argparse.ArgumentParser(description="STT Script - Speech-to-Text Demo")
    parser.add_argument(
        "--variant", 
        choices=["1", "2", "3", "all"], 
        default="all",
        help="Виберіть варіант для запуску (1-3) або 'all' для всіх"
    )
    
    args = parser.parse_args()
    
    print("🎤 STT Script - Демонстрація розпізнавання мовлення")
    print("=" * 60)
    
    # Перевірка доступності моделей
    if not WHISPER_AVAILABLE and not TRANSFORMERS_AVAILABLE:
        print("❌ Не знайдено жодної STT моделі!")
        print("📦 Встановіть залежності:")
        print("   pip install openai-whisper")
        print("   pip install transformers")
        return
    
    # Створення директорій
    Path("data/output").mkdir(parents=True, exist_ok=True)
    
    # Запуск варіантів
    if args.variant in ["1", "all"]:
        variant_1_simple()
    
    if args.variant in ["2", "all"]:
        variant_2_detailed()
    
    if args.variant in ["3", "all"]:
        variant_3_quality_evaluation()
    
    print("\n🎉 Всі варіанти STT завершено!")
    print("📁 Результати збережено в директорії: data/output/")


if __name__ == "__main__":
    main()
