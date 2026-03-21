import pdfplumber

def inspect_pdf(pdf_path, p_idx=0):
    print(f"--- Inspecting {pdf_path} Page {p_idx+1} ---")
    try:
        with pdfplumber.open(pdf_path) as pdf:
            print(f"Total Pages: {len(pdf.pages)}")
            
            # Inspect requested page
            page = pdf.pages[p_idx]
            text = page.extract_text()
            print("--- First 500 chars of Page 1 ---")
            print(text[:500] if text else "No text found")
            
            words = page.extract_words()
            print("\n--- First 20 Words ---")
            for w in words[:20]:
                print(f"'{w['text']}'")
                
            # Let's check a few data lines
            print("\n--- Data Lines Sample ---")
            words.sort(key=lambda w: (round(w['top']), w['x0']))
            lines = []
            current_line = []
            current_y = None
            for w in words:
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
            
            for line in lines[8:25]:
                print(line)
    except Exception as e:
        print(f"Error reading PDF: {e}")

if __name__ == "__main__":
    inspect_pdf("4.pdf", 1)
