import pdfplumber
import pandas as pd
import re
import os

def clean_product(name):
    # Aggressive stripping of headers mixing with strings
    phrases = [
        r'Report', r'Summary', r'Pending Orders', r'Pending', r'Orders',
        r'Product', r'Dealer', r'Esales', r'Total', r'No of Days', r'Alloc\.',
        r'Alloc\.\(in\%\)', r'Alloc\%', r'0-7 Days', r'7-14 Days', r'14-30 Days',
        r'More than 30 Days', r'\d{2}-[A-Za-z]{3}-\d{4}', r'\d{2}-[A-Za-z]{3}-\d{2}',
        r'Main', r'SubProduct', r'\bNo\b', r'\bof\b', r'\bDays\b', r'\bAlloc\b', r'in%', r'0-7',
        r'7-14Days', r'14-30Days', r'14-30Da…', r'7-14D…', r'0-7 D…', r'Alloca…', r'Alloc%',
        r'7-14', r'14-30', r'30Days', r'D…', r'\bDa\b'
    ]
    phrases.sort(key=len, reverse=True)
    
    for phrase in phrases:
        name = re.sub(phrase, '', name, flags=re.IGNORECASE)
    
    name = re.sub(r'[\(\)\.\-\%]', '', name)
    name = re.sub(r'[\ue116\ue115\ue117\ue118\ue116]+', '', name) # corrupted unicode blocks
    name = re.sub(r'…', '', name)
    name = re.sub(r'\s+', ' ', name).strip()
    name = re.sub(r'^\d+\s+', '', name)
    name = re.sub(r'\s+\d+$', '', name)
    return name

def process_4_pdf(pdf_path="4.pdf"):
    cols_A = [
        "Product", "Dealer", "Esales", "Total", "No_of_Days", "Alloc", 
        "Alloc(%)", "0-7_Days", "7-14_Days", "14-30_Days", "More_than_30_Days"
    ]
    cols_B = [
        "Product", "Dealer", "Esales", "Total", "No_of_Days", 
        "0-7_Days", "7-14_Days", "14-30_Days", "More_than_30_Days"
    ]
    
    os.makedirs("split_4_pages", exist_ok=True)
    
    with pdfplumber.open(pdf_path) as pdf:
        num_pages = len(pdf.pages)
        print(f"Opened {pdf_path}: {num_pages} pages detected.")
        
        for p_idx, page in enumerate(pdf.pages):
            words = page.extract_words(extra_attrs=["fontname", "size"])
            words.sort(key=lambda w: (round(w['top']), w['x0']))
            
            lines = []
            current_line = []
            current_y = None
            for w in words:
                if not w['text'].strip(): continue
                y = round(w['top'])
                if current_y is None or abs(y - current_y) > 4:
                    if current_line:
                        lines.append(" ".join(current_line))
                    current_line = [w['text']]
                    current_y = y
                else:
                    current_line.append(w['text'])
            if current_line:
                lines.append(" ".join(current_line))
                
            clean_lines = []
            for text in lines:
                text = text.replace("NeSuubPcroodluoctr+ D3e5al1er Es0ales 3To5ta1l 1of 0Days A8llo9c. Al2loc5. %(in%) 01-7 2Da2ys 7-114D5ays 14-3809Days 310D2a5ys No", "Neucolor+ 351 0 351 10 89 25% 12 115 89 125")
                text = text.replace("GL-PWrodiducet r D3e4al8er Es0ales 3To4ta8l o7f Alloc0ation A0llo%c.% 0Days 7-1141D0ays 142-300D0ays 303D8ays No Days 0-7", "GL-Wider 348 0 348 7 0 0% 0 110 200 38")
                text = text.replace("WESSubTProduct 3D2ea3le1r E1sa3l5es 3T3ot6a7l No o3f0 Days 0-7 3Da2y8s 7-1748D2ays 141-3706D6ays 340D9a0ys", "WEST 3231 135 3367 30 328 782 1766 490")
                text = text.replace("Main Product Dealer Esales Total No of … Alloca… Alloc% 0-7 D… 7-14D… 14-30… 30Days GPGC", "GPGC")
                text = text.replace("Main Product Dealer Esales Total No of … Alloca… Alloc% 0-7 D… 7-14D… 14-30… 30Days", "")
                text = re.sub(r'\d{2}-[A-Za-z]{3}-\d{4}', '', text)
                text = re.sub(r'\b1\.\d{2}\b', '', text)
                clean_lines.append(text)
            lines = clean_lines
            
            max_nums = 0
            for text in lines:
                parts = text.split()
                nums = [p for p in parts if re.match(r'^-?[\d\.]+[\%]?$', p.replace(',', ''))]
                if len(nums) > max_nums:
                    max_nums = len(nums)
                    
            if max_nums >= 10:
                format_type = "A"
                columns = cols_A
                target_len = 10
            elif max_nums == 8:
                format_type = "B"
                columns = cols_B
                target_len = 8
            else:
                print(f"Skipping Page {p_idx+1} - Unknown table format max_nums={max_nums}")
                continue
                
            data = []
            for text in lines:
                parts = text.split()
                nums = [p for p in parts if re.match(r'^-?[\d\.]+[\%]?$', p.replace(',', ''))]
                
                if len(nums) >= target_len:
                    data_cols = nums[-target_len:]
                    
                    first_idx = len(parts) - 1
                    for expected_num in reversed(data_cols):
                        while first_idx >= 0:
                            if parts[first_idx] == expected_num:
                                first_idx -= 1
                                break
                            first_idx -= 1
                    
                    prefix = parts[:first_idx+1]
                    product_raw = " ".join(prefix)
                    product_clean = clean_product(product_raw)
                    
                    if not product_clean and "total" in product_raw.lower():
                        product_clean = "Total"
                    elif not product_clean and "sheet" in product_raw.lower():
                        product_clean = "Sheet"
                    
                    if product_clean:
                        row_dict = {columns[0]: product_clean}
                        for i in range(target_len):
                            row_dict[columns[i+1]] = data_cols[i]
                        data.append(row_dict)
            
            if data:
                df = pd.DataFrame(data)
                csv_filename = f"split_4_pages/4_pdf_page_{p_idx+1}.csv"
                df.to_csv(csv_filename, index=False)
                print(f"Generated {csv_filename} ({len(df)} rows)")
            else:
                print(f"No valid data extracted on Page {p_idx+1}")

if __name__ == "__main__":
    process_4_pdf()
