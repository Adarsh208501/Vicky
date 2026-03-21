# PDF Extraction to Excel Pipeline (`3.pdf`)

This repository contains automated Python scripts to extract complex tabular data dynamically from `3.pdf`, intelligently identifying shifting internal column structures, repairing corrupted document strings, and consolidating the final structured data into a master Excel workbook.

## Setup Instructions

### 1. Prerequisites
Ensure you have **Python 3** installed on your system.

### 2. Install Dependencies
Install the required extraction engines and data structuring libraries using `pip`:
```bash
pip install pandas pdfplumber xlsxwriter
```

## How to Run

### Step 1: Extract PDF to CSV
Run the structural mapping script first. This script scans all 8 core tables embedded inside `3.pdf`, dynamically identifies its three distinct internal column setups (Format A: 8 metrics, Format B: 7 metrics, Format C: 3 metrics), bypasses superimposed text rendering errors natively (like rescuing the `WEST` row), and exports them individually as clean CSV files into the `split_3_pages/` directory.

```bash
python3 extract_3_pdf.py
```

### Step 2: Combine CSVs into an Excel Workbook
Immediately after the pages have run through the extraction suite, run the merger script. This script systematically loops through all 8 of your freshly minted CSV files from `split_3_pages/`, indexes them by sequentially derived numbers recursively, and joins them into a single comprehensive Excel file with each data block preserved securely on its own dedicated spreadsheet tab.

```bash
python3 combine_3_pdf.py
```

## Output Files
Upon successful execution, the dataset will be safely extracted into the following paths in your workspace:
- **`split_3_pages/`**: A folder natively holding the raw isolated mapping configurations per actual PDF page limit (e.g. `3_pdf_page_1.csv` through `3_pdf_page_8.csv`).
- **`consolidated_3_pdf_report.xlsx`**: The ultimate consolidated master Excel workbook mapping all tables intelligently to spreadsheet pages.

## Notes & Modifications
- Do not manually rename or edit the auto-generated output directory (`split_3_pages/`), as the `combine_3_pdf.py` merge script implicitly assumes this directory name exists to find the targets natively.
- To execute this pipeline on an updated `3.pdf` invoice or tracking log, inject your new document at your current workspace's root folder matching its hardcoded `pdf_path` internally inside `extract_3_pdf.py`.
