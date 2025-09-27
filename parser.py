import re
from typing import Dict, Optional

import pdfplumber


class PdfParser:
    """Parse PDF file and extract structured data for Requests and Vehicles.

    The parser extracts:
    - ASVP number from the top-right corner.
    - Full name (PIB) of the debtor from "Параметри запиту".
    - Vehicle information from "Результат обробки запиту" or a raw result message
      if no vehicle data is available.
    """

    def parse(self, file_path: str) -> Dict:
        """Parse a PDF file and return a dictionary containing ASVP, PIB, and vehicle data.

        Args:
            file_path (str): Path to the PDF file.

        Returns:
            Dict: {
                "asvp": str or None,
                "pib": str or None,
                "vehicles": list of dicts with keys:
                    - mark
                    - model
                    - category
                    - year
                    - license_plate
                    - raw_result
            }
        """
        with pdfplumber.open(file_path) as pdf:
            text = "\n".join(
                page.extract_text() for page in pdf.pages if page.extract_text()
            )

        asvp = self._parse_asvp(text)
        pib = self._parse_pib(text)
        return self._parse_result(text, asvp, pib)

    def _parse_asvp(self, text: str) -> Optional[str]:
        """Extract ASVP number from the PDF text.

        Args:
            text (str): Full text of the PDF.

        Returns:
            Optional[str]: ASVP number if found, else None.
        """
        match = re.search(r"АСВП\s*№\s*(\d+)", text)
        return match.group(1) if match else None

    def _parse_pib(self, text: str) -> Optional[str]:
        """Extract debtor's full name (PIB) from the PDF text.

        Args:
            text (str): Full text of the PDF.

        Returns:
            Optional[str]: Full name if found, else None.
        """
        match = re.search(r"Боржник:\s*([А-ЯІЇЄҐ][^\n]*)", text, re.S)
        return match.group(1).strip() if match else None

    def _parse_result(self, text: str, asvp: Optional[str], pib: Optional[str]) -> Dict:
        """Extract vehicle information or raw result from the PDF text.

        Args:
            text (str): Full text of the PDF.
            asvp (Optional[str]): ASVP number.
            pib (Optional[str]): Debtor's full name.

        Returns:
            Dict: Dictionary containing ASVP, PIB, and a list of vehicles.
                  Each vehicle dict contains:
                  - mark
                  - model
                  - category
                  - year
                  - license_plate
                  - raw_result (None if vehicle data exists, or message if no data)
        """
        result_block = re.split(r"Результат обробки запиту:", text)[1]

        # Looking for a message about missing data
        no_data = "В МВС відсутні дані" in result_block

        vehicles = []
        # Parsing vehicles with data
        pattern = re.compile(
            r"Марка ТЗ:\s*([^\n]+)\n"
            r"Модель ТЗ:\s*([^\n]+)\n"
            r"Категорія ТЗ:\s*([^\n]+)\n"
            r"Рік виробництва ТЗ:\s*([^\n]+)\n"
            r"(?:VIN:[^\n]*\n[^\n]*\n)?"
            r"(?:Номер кузова:[^\n]*\n)?"
            r"Номерний знак:\s*([^\n]+)",
            re.S,
        )

        matches = list(pattern.finditer(result_block))
        if matches:
            for match in matches:
                mark, model, category, year, license_plate = match.groups()
                vehicles.append(
                    {
                        "mark": mark.strip(),
                        "model": model.strip(),
                        "category": category.strip(),
                        "year": year.strip(),
                        "license_plate": license_plate.strip(),
                        "raw_result": None,
                    }
                )
            # If some of the records still do not contain data,
            # you can separately add Vehicle with NULL and raw_result
            if no_data:
                vehicles.append(
                    {
                        "mark": None,
                        "model": None,
                        "category": None,
                        "year": None,
                        "license_plate": None,
                        "raw_result": "В МВС відсутні дані",
                    }
                )
            return {"asvp": asvp, "pib": pib, "vehicles": vehicles}

        else:
            # No vehicle found → one Vehicle from raw_result
            vehicles.append(
                {
                    "mark": None,
                    "model": None,
                    "category": None,
                    "year": None,
                    "license_plate": None,
                    "raw_result": result_block.split("\nВідповідь отримано:")[
                        0
                    ].strip(),
                }
            )
            return {"asvp": asvp, "pib": pib, "vehicles": vehicles}
