import gc
import io
import logging
import os
import shutil
from typing import Dict, Optional

import pdfplumber
from PIL import Image

logger = logging.getLogger(__name__)


def _find_tesseract_cmd() -> Optional[str]:
    """Ищет бинарник tesseract в PATH или стандартных директориях Windows."""
    cmd = shutil.which("tesseract")
    if cmd:
        return cmd
    win_candidates = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    ]
    for path in win_candidates:
        if os.path.isfile(path):
            return path
    return None


def _get_ocr_engine():
    """Возвращает (pytesseract_module, lang_string) или (None, '') если OCR недоступен."""
    try:
        import pytesseract
    except ImportError:
        return None, ""

    cmd = _find_tesseract_cmd()
    if not cmd:
        return None, ""

    pytesseract.pytesseract.tesseract_cmd = cmd
    try:
        langs = set(pytesseract.get_languages(config=""))
    except Exception:
        langs = {"eng"}

    preferred = [code for code in ("rus", "kaz", "eng") if code in langs]
    lang_str = "+".join(preferred) if preferred else "eng"
    return pytesseract, lang_str


def extract_text_from_pdf_detailed(
    file_bytes: bytes, enable_ocr: bool = True, max_ocr_pages: int = 15
) -> Dict[str, object]:
    """
    Извлекает текст из PDF. Если текстовый слой отсутствует (скан),
    при наличии Tesseract OCR автоматически распознаёт до max_ocr_pages страниц.
    """
    text_parts = []
    pages_count = 0
    is_scanned = False
    ocr_used = False
    warning: Optional[str] = None

    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            pages_count = len(pdf.pages)
            for page in pdf.pages:
                extracted = page.extract_text()
                if extracted:
                    text_parts.append(extracted)

            combined = "\n".join(text_parts).strip()

            # Если текстового слоя нет — это скан PDF
            if len(combined) < 20 and pages_count > 0:
                is_scanned = True
                if enable_ocr:
                    pytesseract, lang_str = _get_ocr_engine()
                    if pytesseract is not None:
                        ocr_parts = []
                        pages_to_scan = min(pages_count, max_ocr_pages)
                        for idx in range(pages_to_scan):
                            page = pdf.pages[idx]
                            img = None
                            try:
                                img = page.to_image(resolution=150).original
                                page_text = pytesseract.image_to_string(img, lang=lang_str)
                                if page_text and page_text.strip():
                                    ocr_parts.append(page_text.strip())
                            finally:
                                if img is not None:
                                    img.close()
                                gc.collect()
                        combined = "\n".join(ocr_parts).strip()
                        ocr_used = True
                        if pages_count > max_ocr_pages:
                            warning = (
                                f"PDF является сканом ({pages_count} стр.). "
                                f"Для экономии памяти OCR выполнен для первых {max_ocr_pages} страниц."
                            )
                    else:
                        warning = (
                            "Загруженный PDF является сканом без текстового слоя, а движок Tesseract OCR "
                            "не установлен в системе. Распознайте PDF или загрузите DOCX/TXT."
                        )
                else:
                    warning = "Загруженный PDF является сканом без текстового слоя."

        return {
            "text": combined,
            "is_scanned": is_scanned,
            "ocr_used": ocr_used,
            "warning": warning,
            "pages": pages_count,
        }
    except Exception as e:
        logger.exception("Error parsing PDF: %s", e)
        raise ValueError(f"Не удалось прочитать PDF файл: {e}") from e


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Обратно совместимая функция: возвращает только извлечённый текст PDF."""
    return str(extract_text_from_pdf_detailed(file_bytes).get("text", ""))


def extract_text_from_image_detailed(file_bytes: bytes) -> Dict[str, object]:
    """Распознаёт текст с изображения (.png/.jpg/.jpeg) через локальный Tesseract OCR."""
    pytesseract, lang_str = _get_ocr_engine()
    if pytesseract is None:
        return {
            "text": "",
            "is_scanned": True,
            "ocr_used": False,
            "warning": (
                "Для распознавания изображений (.png/.jpg) требуется Tesseract OCR "
                "(tesseract-ocr). В текущем окружении бинарник Tesseract не найден."
            ),
            "pages": 1,
        }

    img = None
    try:
        img = Image.open(io.BytesIO(file_bytes))
        text = pytesseract.image_to_string(img, lang=lang_str).strip()
        return {
            "text": text,
            "is_scanned": True,
            "ocr_used": True,
            "warning": None if text else "Не удалось распознать текст на изображении.",
            "pages": 1,
        }
    except Exception as e:
        logger.exception("Error parsing image via OCR: %s", e)
        raise ValueError(f"Не удалось обработать изображение: {e}") from e
    finally:
        if img is not None:
            img.close()
        gc.collect()
