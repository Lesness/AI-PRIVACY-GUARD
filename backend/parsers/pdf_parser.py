import pdfplumber
import io

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Извлекает текст из PDF файла."""
    text = ""
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"
    except Exception as e:
        print(f"Error parsing PDF: {e}")
    return text.strip()
