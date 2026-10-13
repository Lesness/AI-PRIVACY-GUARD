import docx
import io

def extract_text_from_docx(file_bytes: bytes) -> str:
    """Извлекает текст из DOCX файла."""
    text = ""
    try:
        doc = docx.Document(io.BytesIO(file_bytes))
        for para in doc.paragraphs:
            text += para.text + "\n"
    except Exception as e:
        print(f"Error parsing DOCX: {e}")
    return text.strip()
