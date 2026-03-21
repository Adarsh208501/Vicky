import os
from PyPDF2 import PdfReader, PdfWriter

def split_pdf(input_pdf, output_dir):
    """
    Splits a multi-page PDF into individual single-page PDFs.
    
    Args:
        input_pdf (str): Path to the input PDF file.
        output_dir (str): Directory where the individual pages will be saved.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    try:
        reader = PdfReader(input_pdf)
        num_pages = len(reader.pages)
        print(f"Found {num_pages} pages in {input_pdf}")

        for i in range(num_pages):
            writer = PdfWriter()
            writer.add_page(reader.pages[i])
            
            output_filename = os.path.join(output_dir, f"page_{i + 1}.pdf")
            with open(output_filename, "wb") as out_file:
                writer.write(out_file)
                
            if (i + 1) % 10 == 0 or i == num_pages - 1:
                print(f"Saved {output_filename}")
                
        print(f"Successfully split {input_pdf} into {num_pages} individual pages in '{output_dir}/'")

    except Exception as e:
        print(f"Error splitting PDF: {e}")

if __name__ == "__main__":
    input_file = "2.pdf"
    output_folder = "split_pages"
    
    if os.path.exists(input_file):
        split_pdf(input_file, output_folder)
    else:
        print(f"Error: {input_file} not found in the current directory.")
