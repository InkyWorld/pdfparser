from openpyxl import Workbook


class ExcelExporter:
    """Responsible only for exporting data to an Excel file."""

    def export(self, requests, file_name="vehicles.xlsx"):
        """Export requests and their vehicles to an Excel file.

        Args:
            requests (list[Request]): List of Request objects.
            file_name (str): Name of the Excel file to save.
        """
        wb = Workbook()
        ws = wb.active
        assert ws is not None, "Active worksheet should not be None"
        ws.append(
            [
                "АСВП",
                "ПІБ",
                "Марка",
                "Модель",
                "Категорія",
                "Рік",
                "Номерний знак",
                "Результат",
            ]
        )

        for req in requests:
            vehicles = req.vehicles or []
            if vehicles:
                for v in vehicles:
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
