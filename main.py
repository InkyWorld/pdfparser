from pathlib import Path

from tqdm import tqdm

from exporters import ExcelExporter
from parser import PdfParser
from repository import Repository

PDF_DIR = "pdf_files"


def main():
    parser = PdfParser()
    repo = Repository()
    exporter = ExcelExporter()

    pdf_dir = Path(PDF_DIR)
    pdf_files = list(pdf_dir.glob("*.pdf"))

    for f in tqdm(pdf_files, desc="Processing PDFs", unit="file"):
        try:
            data = parser.parse(str(f))
            repo.add_request(data)
        except Exception as e:
            print(f"❌ Error in {f.name}: {e}")

    requests = repo.get_all_requests()
    exporter.export(requests)
    print("🎉 Done! Data saved in vehicles.db and vehicles.xlsx")


if __name__ == "__main__":
    main()
