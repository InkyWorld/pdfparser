from pathlib import Path
from tqdm import tqdm

# Імпортуємо фабрику, абстракцію І ВСІ КОНКРЕТНІ РЕАЛІЗАЦІЇ
from exporters_modified import (
    ExportFabrica,
    Exporter,
    ExcelExporter,
    CsvExporter,
    JsonExporter,
    DocxExporter,
)
from parser import PdfParser
from repository import Repository

PDF_DIR = "pdf_files"

# Визначаємо список файлів, у які хочемо експортувати
OUTPUT_FILES = [
    "vehicles.xlsx",
    "vehicles.csv",
    "vehicles.json",
    "vehicles.docx",
]


def create_configured_factory() -> ExportFabrica:
    """
    Створює, конфігурує та повертає екземпляр ExportFabrica.
    Це "Composition Root" для модуля експорту.
    """
    
    # 1. Словник для реєстрації (поза класом фабрики)
    exporters_map = {
        ".xlsx": ExcelExporter,
        ".csv": CsvExporter,
        ".json": JsonExporter,
        ".docx": DocxExporter,
    }

    # 2. Створення екземпляра фабрики
    factory_instance = ExportFabrica()

    # 3. Реєстрація всіх розширень зі словника
    for extension, exporter_class in exporters_map.items():
        factory_instance.register_exporter(extension, exporter_class)

    return factory_instance


def main():
    parser = PdfParser()
    repo = Repository()
    
    # Створюємо один, повністю налаштований екземпляр фабрики
    export_factory = create_configured_factory()

    pdf_dir = Path(PDF_DIR)
    pdf_files = list(pdf_dir.glob("*.pdf"))

    if not pdf_files:
        print(f"Попередження: у директорії {PDF_DIR} не знайдено PDF файлів.")
        return

    for f in tqdm(pdf_files, desc="Обробка PDF", unit="file"):
        try:
            data = parser.parse(str(f))
            repo.add_request(data)
        except Exception as e:
            print(f"❌ Помилка в {f.name}: {e}")

    # Отримуємо всі запити з БД
    requests = repo.get_all_requests()
    if not requests:
        print("У базі даних немає даних для експорту.")
        return

    print(f"\nРозпочинаю експорт {len(requests)} запитів...")

    # Цикл експорту у різні формати
    for file_name in OUTPUT_FILES:
        try:
            # 1. Фабрика викликається і повертає потрібний експортер
            exporter: Exporter = export_factory(file_name)

            # 2. Викликаємо експорт (DIP/LSP)
            exporter.export(requests, file_name)
            print(f"✅ Успішно експортовано дані в {file_name}")

        except ValueError as e:
            # Обробка непідтримуваного формату
            print(f"⚠️ Помилка експорту в {file_name}: {e}")
        except ImportError as e:
            # Обробка відсутньої залежності (напр. python-docx)
            print(f"⚠️ Помилка експорту в {file_name}: відсутня бібліотека '{e.name}'")
        except Exception as e:
            # Загальна обробка помилок
            print(f"❌ Невідома помилка при експорті в {file_name}: {e}")

    print("\n🎉 Готово! Дані збережено в vehicles.db та експортовано.")


if __name__ == "__main__":
    main()