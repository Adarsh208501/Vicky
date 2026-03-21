import pandas as pd
import glob
import os
import re

def combine_csvs_for_3_pdf(input_dir, output_excel):
    csv_files = glob.glob(os.path.join(input_dir, "*.csv"))
    # Sort them by page number
    csv_files.sort(key=lambda x: int(re.search(r'3_pdf_page_(\d+)', os.path.basename(x)).group(1)))
    
    dataframes = []
    
    for file in csv_files:
        print(f"Reading {file}...")
        try:
            df = pd.read_csv(file)
            page_num = re.search(r'3_pdf_page_(\d+)', os.path.basename(file)).group(1)
            dataframes.append((page_num, df))
        except Exception as e:
            print(f"Error reading {file}: {e}")
            
    if not dataframes:
        print("No CSV files found to combine.")
        return
        
    print(f"Writing {len(dataframes)} sheets to {output_excel}...")
    
    with pd.ExcelWriter(output_excel, engine='xlsxwriter') as writer:
        for page_num, df in dataframes:
            # Name sheets Page_1, Page_2, etc.
            sheet_name = f"Page_{page_num}"
            df.to_excel(writer, sheet_name=sheet_name, index=False)
            
    print(f"Successfully generated {output_excel} with {len(dataframes)} sheets.")

if __name__ == "__main__":
    combine_csvs_for_3_pdf("split_3_pages", "consolidated_3_pdf_report.xlsx")
