# PDF Parser for Vehicle Data

This project parses structured PDF reports containing vehicle information, stores the data in a SQLite database, and exports it to an Excel file.

## Features

- Parse PDFs with a structured template:
  - Extract ASVP number, debtor full name
  - Extract vehicle data (brand, model, category, year, license plate)
  - Handle cases when no vehicle data is available
- Store parsed data in SQLite using SQLAlchemy ORM
- Export all data to Excel (`.xlsx`) using `openpyxl`
- Safe handling of optional fields
- Progress bar for PDF processing using `tqdm`


## Project Structure

```text
├── parser.py # PDF parsing logic
├── repository.py # Database repository (SQLAlchemy)
├── exporters.py # Excel export logic
├── main.py # Entry point to process PDFs
├── models.py # SQLAlchemy models: Request, Vehicle
├── pdf_files/ # Directory with input PDF files
├── vehicles.db # SQLite database (created automatically)
├── vehicles.xlsx # Excel export file
└── README.md
```
## Installation

1. Clone the repository:

```bash
git clone https://github.com/yourusername/pdf-vehicle-parser.git
cd pdf-vehicle-parser
```
2. Install dependencies with Poetry:
```bash
poetry install
```
## Usage
1. #### Place your PDF files in the pdf_files/ directory.

2. #### Run the parser:
```bash
poetry run python main.py
```
3. #### The script will:
    * Parse all PDFs in pdf_files/
    * Save data to vehicles.db
    * Export data to vehicles.xlsx
    * Display a progress bar
## Database Schema

* ### Request
    * id (Primary Key)
    * asvp — ASVP number
    * pib — debtor full name

* ### Vehicle
    * id (Primary Key)
    * request_id (Foreign Key → Request.id)
    * mark — brand
    * model — model
    * category — category
    * license_plate — license plate
    * raw_result — raw result text if no vehicle data
