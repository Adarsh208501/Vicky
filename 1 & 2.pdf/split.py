import pdfplumber
import pandas as pd
import re
import os
import glob

def clean_buyer_name(name):
    name = re.sub(r'rank Zone.*', '', name)
    name = re.sub(r'Sl_no\s+\uf090\s+Buyer.*', '', name)
    
    phrases = [
        r'TargetMTD', r'TargetMT…', r'Target', r'CEO', r'MOU(/Day_fp)?', r'MOU', 
        r'MeasurenEW_fp', r'Sales Plan/Day_fp', r'Sales Plan', r'Sl_no',
        r'Dispatch(\(MT/DAY…\))?', r'Dispatch(\(MT/DA…\))?', r'Dispatch(\(MT/D…\))?', r'Dispatch', 
        r'AvgActQty_fp', 
        r'Order Booking(\s*\(%…\))?', r'Order Booking(\s*\(…\))?', r'Order Booking', 
        r'Pending Order(\s*\(…\))?', r'Pending Or…', r'Pending Order', r'Pending',
        r'Category', r'Zone', r'rank', r'CombinedStates',
        r'\(MT/DAY…', r'\(MT/DA…', r'\(MT/D…',  r'\(%\s*of\s*S…', r'\(%\s*of',
        r'\(%…', r'\(…', r'MT/D of No of', r'MT/D of', r'No of\b', r'MT/D\b',
        r'\ufce4', r'\bof\b', r'\bNo\b', r'\uece4'
    ]
    phrases.sort(key=len, reverse=True)
    name = re.sub(r'[\ue116\ue115\ue117\ue118\ufce4\uece4]+', '', name)
    for phrase in phrases:
        name = re.sub(phrase, '', name, flags=re.IGNORECASE)
        
    name = re.sub(r'[…\(\)]', '', name)
    name = re.sub(r'\s*%\s*', ' ', name)
    name = re.sub(r'\bMT/DAY\b', '', name)
    name = re.sub(r'\bMT/DA\b', '', name)
    name = re.sub(r'FY\s*\d+-\d+', '', name)
    name = re.sub(r'MT/Day', '', name, flags=re.IGNORECASE)
    name = re.sub(r'LastMonth', '', name, flags=re.IGNORECASE)
    name = re.sub(r'No of Days', '', name, flags=re.IGNORECASE)
    
    name = re.sub(r'\s+', ' ', name).strip()
    name = re.sub(r'^\d+\s+', '', name)
    name = re.sub(r'\s+\d+$', '', name)
    # Remove spurious leading "S " only from known geographic zone/total names
    name = re.sub(r'^S\s+(Siliguri|Rajasthan|Total)', r'\1', name, flags=re.IGNORECASE)
    
    parts = name.split()
    if len(parts) >= 2 and parts[-1] == parts[-2]:
        parts.pop()
        name = " ".join(parts)
    return name

def extract_page_1_type(page):
    columns = [
        "Buyer/Category", "Target(MT/Day)", "MOU(MT/Day)", 
        "LastMonth_Dispatch(MT/Day)", "Sales_Plan(MT/Day)", "Dispatch(MT/Day)", 
        "Dispatch(%_of_Sales_Plan)", "Order_Booking(MT/Day)", "Order_Booking(%)", 
        "Pending_Order(Days)"
    ]
    words = page.extract_words(extra_attrs=["fontname", "size"])
    valid_words = [w for w in words if "SegoeUI" not in w['fontname']]
    settings = {"horizontal_strategy": "lines", "vertical_strategy": "lines"}
    tables = page.find_tables(settings)
    if not tables:
        return None
    table = tables[0]
    
    raw_rows = []
    for row in table.rows:
        row_data = []
        for cell in row.cells:
            if cell is None:
                continue
            x0, top, x1, bottom = cell
            cell_words = [w for w in valid_words if x0 <= (w['x0']+w['x1'])/2 <= x1 and top <= (w['top']+w['bottom'])/2 <= bottom]
            cell_words.sort(key=lambda w: (round(w['top']), w['x0']))
            text = " ".join([w['text'] for w in cell_words])
            text = " ".join(text.split())
            if text:
                row_data.append(text)
        
        non_empty = [x for x in row_data if x]
        if not non_empty:
            continue
            
        cleaned_non_empty = []
        for x in non_empty:
            c = re.sub(r'[\ue116\ue115\ue117\ue118]+', '', x)
            c = re.sub(r'TargetMTD|TargetMT…|Target|MOU/Day_fp|MeasurenEW_fp|Sales Plan/Da…|Sales Plan/Day_fp|Dispatch\(MT/…|Dispatch\s*\(\%\s*…|AvgActQty_fp|Order Bookin…|Pending Or…', '', c, flags=re.IGNORECASE)
            c = re.sub(r'[…\(\)]', '', c).strip()
            cleaned_non_empty.append(c) if c else None
        non_empty = cleaned_non_empty
            
        numbers = [x for x in non_empty if re.match(r'^-?[\d\.]+[\%]?$', x.replace(',', ''))]
        
        if len(numbers) >= 9:
            data_cols = numbers[-9:]
            first_idx = len(non_empty) - 1
            for expected_num in reversed(data_cols):
                while first_idx >= 0:
                    if non_empty[first_idx] == expected_num:
                        first_idx -= 1
                        break
                    first_idx -= 1
                    
            prefix = non_empty[:first_idx+1]
            buyer = clean_buyer_name(" ".join(prefix))
            raw_rows.append({"buyer": buyer, "numbers": data_cols})
        elif len(non_empty) == 1 and not numbers:
            buyer = clean_buyer_name(non_empty[0])
            if buyer:
                raw_rows.append({"buyer": buyer, "numbers": []})

    resolved_data = []
    skip_next = False
    
    for i, row in enumerate(raw_rows):
        if skip_next:
            skip_next = False
            continue
            
        buyer = row["buyer"]
        numbers = row["numbers"]
        
        if numbers:
            final_buyer = buyer
            
            if i + 1 < len(raw_rows):
                next_row = raw_rows[i+1]
                if next_row["buyer"] and not next_row["numbers"]:
                    if i + 2 < len(raw_rows):
                        row_after_next = raw_rows[i+2]
                        if row_after_next["buyer"] or not row_after_next["numbers"]:
                            final_buyer += " " + next_row["buyer"]
                            skip_next = True
                            
            if not final_buyer and i > 0:
                if raw_rows[i-1]["buyer"] and not raw_rows[i-1]["numbers"]:
                    final_buyer = raw_rows[i-1]["buyer"]
                    
            final_buyer = clean_buyer_name(final_buyer)
            resolved_data.append({
                columns[0]: final_buyer.strip(),
                columns[1]: numbers[0],
                columns[2]: numbers[1],
                columns[3]: numbers[2],
                columns[4]: numbers[3],
                columns[5]: numbers[4],
                columns[6]: numbers[5],
                columns[7]: numbers[6],
                columns[8]: numbers[7],
                columns[9]: numbers[8]
            })

    if not resolved_data:
        return None
        
    df = pd.DataFrame(resolved_data)
    df = df[df["Buyer/Category"].str.strip() != ""]
    return df

def extract_page_2_type(page):
    columns = [
        "Buyer/Category", "MOU(MT/Day)", "LastMonth_Dispatch(MT/Day)", 
        "Sales_Plan(MT/Day)", "Dispatch(MT/Day)", "Dispatch(%_of_Sales_Plan)", 
        "Order_Booking(MT/Day)", "Order_Booking(%)", "Pending_Order(Days)"
    ]
    words = page.extract_words(extra_attrs=["fontname", "size"])
    words.sort(key=lambda w: (round(w['top']), w['x0']))
    
    lines = []
    current_line = []
    current_y = None
    
    for w in words:
        y = round(w['top'])
        if current_y is None or abs(y - current_y) > 4:
            if current_line:
                lines.append([w['text'] for w in current_line])
            current_line = [w]
            current_y = y
        else:
            current_line.append(w)
    if current_line:
        lines.append([w['text'] for w in current_line])
        
    data = []
    for raw_line in lines:
        line = []
        for x in raw_line:
            c = re.sub(r'[\ue116\ue115\ue117\ue118]+', '', x)
            c = re.sub(r'TargetMTD|TargetMT…|Target|MOU/Day_fp|MeasurenEW_fp|Sales Plan/Da…|Sales Plan/Day_fp|Dispatch\(MT/…|Dispatch\s*\(\%\s*…|AvgActQty_fp|Order Bookin…|Pending Or…', '', c, flags=re.IGNORECASE)
            c = re.sub(r'[…\(\)]', '', c).strip()
            if c:
                line.append(c)
                
        text = " ".join(line)
        numbers = [x for x in line if re.match(r'^-?[\d\.]+[\%]?$', x.replace(',', ''))]
        
        if len(numbers) >= 8:
            data_cols = numbers[-8:]
            first_idx = len(line) - 1
            for expected_num in reversed(data_cols):
                while first_idx >= 0:
                    if line[first_idx] == expected_num:
                        first_idx -= 1
                        break
                    first_idx -= 1
            
            prefix = line[:first_idx+1]
            prefix_text = " ".join(prefix)
            buyer_name = clean_buyer_name(prefix_text)
            
            if buyer_name and buyer_name != "Total" and not buyer_name.startswith("MOU"):
                data.append({
                    columns[0]: buyer_name,
                    columns[1]: data_cols[0],
                    columns[2]: data_cols[1],
                    columns[3]: data_cols[2],
                    columns[4]: data_cols[3],
                    columns[5]: data_cols[4],
                    columns[6]: data_cols[5],
                    columns[7]: data_cols[6],
                    columns[8]: data_cols[7]
                })
                
    if not data:
        return None
        
    df = pd.DataFrame(data)
    df = df[df["Buyer/Category"].str.strip() != ""]
    return df

def get_page_format_type(page):
    words = page.extract_words()
    words.sort(key=lambda w: (round(w['top']), w['x0']))
    
    lines = []
    current_line = []
    current_y = None
    for w in words:
        y = round(w['top'])
        if current_y is None or abs(y - current_y) > 4:
            if current_line:
                lines.append([w['text'] for w in current_line])
            current_line = [w]
            current_y = y
        else:
            current_line.append(w)
    if current_line:
        lines.append([w['text'] for w in current_line])
        
    for line in lines:
        text = " ".join(line)
        if len(text) > 20:
            nums = [x for x in line if re.match(r'^-?[\d\.]+[\%]?$', x.replace(',', ''))]
            if len(nums) >= 9:
                return 1
            
    return 2

def process_file(pdf_path, output_dir):
    filename = os.path.basename(pdf_path)
    csv_path = os.path.join(output_dir, filename.replace(".pdf", ".csv"))
    
    with pdfplumber.open(pdf_path) as pdf:
        page = pdf.pages[0]
        format_type = get_page_format_type(page)
        
        df = None
        if format_type == 1:
            df = extract_page_1_type(page)
            if df is None or df.empty:
                df = extract_page_2_type(page)
        else:
            df = extract_page_2_type(page)
            if df is None or df.empty:
                df = extract_page_1_type(page)
            
        if df is not None and not df.empty:
            df.to_csv(csv_path, index=False)
            print(f"Processed: {filename} ({len(df)} rows)")
        else:
            print(f"FAILED: {filename}")

if __name__ == "__main__":
    pdf_files = glob.glob("split_pages/*.pdf")
    pdf_files.sort(key=lambda x: int(re.search(r'page_(\d+)', x).group(1)))
    
    for pdf_file in pdf_files:
        process_file(pdf_file, "split_pages")