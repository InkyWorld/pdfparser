import abc
import csv
import json
from pathlib import Path
from typing import List, Dict, Any, Type

# Використовуємо моделі для анотації типів
from models import Request

# Прямий імпорт. Якщо бібліотека 'python-docx' не встановлена,
# програма коректно впаде з помилкою ImportError при спробі
# зареєструвати DocxExporter.
from docx import Document
from openpyxl import Workbook


class Exporter(abc.ABC):
    """
    Абстрактний базовий клас (інтерфейс) для всіх експортерів.
    Визначає єдиний метод 'export', який мають реалізувати всі дочірні класи.
    Це відповідає принципам OCP, LSP та DIP.
    """

    # Спільні заголовки для всіх форматів
    HEADERS = [
        "АСВП",
        "ПІБ",
        "Марка",
        "Модель",
        "Категорія",
        "Рік",
        "Номерний знак",
        "Результат",
    ]

    @abc.abstractmethod
    def export(self, requests: List[Request], file_name: str) -> None:
        """
        Абстрактний метод для експорту даних.

        Args:
            requests (list[Request]): Список об'єктів Request.
            file_name (str): Ім'я файлу для збереження.
        """
        raise NotImplementedError


class ExcelExporter(Exporter):
    """
    Конкретна реалізація експортера для .xlsx файлів.
    Відповідає принципу SRP.
    """

    def export(self, requests: List[Request], file_name: str) -> None:
        wb = Workbook()
        ws = wb.active
        assert ws is not None, "Active worksheet should not be None"
        ws.append(self.HEADERS)

        for req in requests:
            # Парсер завжди створює хоча б один 'vehicle' (навіть з raw_result)
            for v in req.vehicles:
                ws.append(
                    [
                        req.asvp,
                        req.pib,
                        v.mark,
                        v.model,
                        v.category,
                        v.year,
                        v.license_plate,
                        v.raw_result,
                    ]
                )

        wb.save(file_name)


class CsvExporter(Exporter):
    """
    Конкретна реалізація експортера для .csv файлів.
    Відповідає принципу SRP.
    """

    def export(self, requests: List[Request], file_name: str) -> None:
        with open(file_name, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(self.HEADERS)

            for req in requests:
                for v in req.vehicles:
                    writer.writerow(
                        [
                            req.asvp,
                            req.pib,
                            v.mark,
                            v.model,
                            v.category,
                            v.year,
                            v.license_plate,
                            v.raw_result,
                        ]
                    )


class JsonExporter(Exporter):
    """
    Конкретна реалізація експортера для .json файлів.
    Відповідає принципу SRP.
    """

    def export(self, requests: List[Request], file_name: str) -> None:
        data_to_export = []
        for req in requests:
            for v in req.vehicles:
                data_to_export.append(
                    {
                        self.HEADERS[0]: req.asvp,
                        self.HEADERS[1]: req.pib,
                        self.HEADERS[2]: v.mark,
                        self.HEADERS[3]: v.model,
                        self.HEADERS[4]: v.category,
                        self.HEADERS[5]: v.year,
                        self.HEADERS[6]: v.license_plate,
                        self.HEADERS[7]: v.raw_result,
                    }
                )

        with open(file_name, "w", encoding="utf-8") as f:
            json.dump(data_to_export, f, ensure_ascii=False, indent=4)


class DocxExporter(Exporter):
    """
    Конкретна реалізація експортера для .docx файлів.
    Відповідає принципу SRP.
    """

    def export(self, requests: List[Request], file_name: str) -> None:
        # Перевірку на 'Document is None' видалено.
        doc = Document()
        doc.add_heading("Звіт по транспортних засобах", 0)

        table = doc.add_table(rows=1, cols=len(self.HEADERS))
        table.style = "Table Grid"

        # Запис заголовків
        hdr_cells = table.rows[0].cells
        for i, header in enumerate(self.HEADERS):
            hdr_cells[i].text = header

        # Запис даних
        for req in requests:
            for v in req.vehicles:
                row_cells = table.add_row().cells
                row_data = [
                    req.asvp,
                    req.pib,
                    v.mark,
                    v.model,
                    v.category,
                    v.year,
                    v.license_plate,
                    v.raw_result,
                ]
                for i, data in enumerate(row_data):
                    # Захист від None значень
                    row_cells[i].text = str(data or "")

        doc.save(file_name)


class ExportFabrica:
    """
    Фабрика, що створює експортери на основі розширення файлу.
    Реалізована як "callable" об'єкт (через __call__).
    
    Фабрика тепер не знає про конкретні типи; вона лише зберігає
    мапінг "розширення -> клас" і створює екземпляри.
    
    Реєстрація відбувається ззовні через 'register_exporter' (OCP).
    """

    def __init__(self):
        """Ініціалізація пустого словника-реєстру."""
        self._exporters: Dict[str, Type[Exporter]] = {}

    def register_exporter(self, extension: str, exporter_class: Type[Exporter]):
        """
        Публічний метод для реєстрації нових експортерів (OCP).
        Клієнт (напр. main.py) викликає цей метод для конфігурації фабрики.
        """
        self._exporters[extension.lower()] = exporter_class

    def __call__(self, file_name: str) -> Exporter:
        """
        Робить фабрику "викличною".
        Шукає в реєстрі потрібний клас експортера за розширенням файлу
        та повертає *екземпляр* цього класу.
        """
        extension = Path(file_name).suffix.lower()
        exporter_class = self._exporters.get(extension)

        if not exporter_class:
            raise ValueError(f"Непідтримуваний формат файлу: {extension}")

        # Створення екземпляра експортера
        return exporter_class()