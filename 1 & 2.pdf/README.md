# Consolidated PDF to Excel Sales Report Extractor

This tool automates the process of extracting complex Sales Report PDF tables into a single formatted Excel document. It inherently accounts for heavily modified tables including overlapping text, varying number columns (9-metric targets vs 8-metric targets arrays), multi-line wrapped text, and font corruption.

## Prerequisites

Before running the scripts, ensure your system has Python 3 installed. You will also need to install the following required packages:

```bash
pip install pdfplumber pandas openpyxl xlsxwriter PyPDF2
```

## Directory Setup

1. Place the master PDF report in the root directory and name it `Report.pdf`.
2. Ensure you have the following scripts available in your root directory:
   - `extract_pages.py`
   - `split.py`
   - `combine.py`
3. A `split_pages/` directory will be automatically utilized or created during the process.

## Instructions

The process runs in three distinct steps.

### Step 1: Split Master PDF into Individual Pages
This script reads the main `Report.pdf` and splits it into individual single-page PDFs, saving them directly into the `split_pages/` directory.

**Command:**
```bash
python extract_pages.py
```

### Step 2: Extract PDF Pages to CSV
This script reads every single PDF from the `split_pages/` directory, mathematically determines its formatting layout, strips out broken header injections, and writes a corresponding `.csv` containing the parsed data directly back into `split_pages/`.

**Command:**
```bash
python split.py
```

### Step 3: Consolidate CSVs into Excel
This script takes all the exported `.csv` files stored in `split_pages/` and writes each page's data into its own separate sheet. The aggregated data is exported to an Excel file with individualized tabs for each extracted page.

**Command:**
```bash
python combine.py
```

## Output
The final processed file will be generated in your root directory as `consolidated_sales_report.xlsx`.
