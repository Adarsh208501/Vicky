# PDF Extraction to Excel Pipeline

This project contains automated Python scripts to extract complex tabular data from PDF files, process them into individual CSVs, and merge them into a natively structured consolidated Excel workbook. It handles challenging PDF layouts including multi-line cells, overlapping headers, and superimposition text corruption.

## Setup Instructions

### 1. Prerequisites
Ensure you have **Python 3** installed on your system.

### 2. Install Dependencies
Open your terminal and install the required Python packages by running:
```bash
pip install pandas pdfplumber xlsxwriter
```

## How to Run

### Step 1: Extract PDF to CSV
Run the extraction script first. This script reads the target PDF (`4.pdf`), intelligently counts and maps the column structures dynamically across varying pages, mathematically reconstructs merged PDF text, and outputs each table securely as a separate CSV file into the `split_4_pages/` directory.

```bash
python3 extract_4_pdf.py
```

### Step 2: Combine CSVs into an Excel Workbook
Immediately after the pages have been successfully extracted, run the merger script. This script iteratively scans the CSV files from `split_4_pages/`, sequences them by page number, and dynamically merges them into a single comprehensive Excel file with each page preserved on its own dedicated spreadsheet tab.

```bash
python3 combine_4_pdf.py
```

## Project Output Files
Upon successful execution, the following outputs will be located inside your root directory:
- **`split_4_pages/`**: A folder containing the raw extracted structural data for each individual page as `4_pdf_page_1.csv`, `4_pdf_page_2.csv`, etc.
- **`consolidated_4_pdf_report.xlsx`**: The final master Excel workbook combining all pages into standard tabs.

## Configuration Notes
- Do not manually rename or tamper with the output directories (`split_4_pages/`), as the `combine_4_pdf.py` script requires that exact path to generate the Excel file.
- If you wish to process a new PDF in the future, simply drag it into this environment and update the `pdf_path` variable targeting inside `extract_4_pdf.py`.
