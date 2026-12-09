import logging
import os
from typing import Any, Dict, List

import uvicorn
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

try:
    from backend.ml_core.analyzer import PrivacyAnalyzer
    from backend.ml_core.masker import PrivacyMasker
    from backend.parsers.docx_parser import extract_text_from_docx
    from backend.parsers.pdf_parser import extract_text_from_image_detailed, extract_text_from_pdf_detailed
except ImportError:
    from ml_core.analyzer import PrivacyAnalyzer
    from ml_core.masker import PrivacyMasker
    from parsers.docx_parser import extract_text_from_docx
    from parsers.pdf_parser import extract_text_from_image_detailed, extract_text_from_pdf_detailed

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("lawlight.api")

MAX_FILE_SIZE_BYTES = 15 * 1024 * 1024  # 15 MB

raw_origins = os.getenv("CORS_ORIGINS", "http://localhost:8501,http://127.0.0.1:8501")
allowed_origins = [o.strip() for o in raw_origins.split(",") if o.strip()]
allow_creds = "*" not in allowed_origins

app = FastAPI(title="AI Privacy Guard API", version="1.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=allow_creds,
    allow_methods=["*"],
    allow_headers=["*"],
)

analyzer = PrivacyAnalyzer()
masker = PrivacyMasker()


@app.get("/")
def read_root():
    return {"status": "ok", "service": "AI Privacy Guard (LawLight)", "version": "1.1.0"}


@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "AI Privacy Guard (LawLight)", "version": "1.1.0"}


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """Принимает файл (.txt, .pdf, .docx, .png, .jpg, .jpeg), извлекает текст и анализирует ПД."""
    content = await file.read()
    if len(content) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(status_code=413, detail="Файл превышает допустимый размер 15 МБ.")

    filename = (file.filename or "document").lower()
    metadata: Dict[str, Any] = {"is_scanned": False, "ocr_used": False, "warning": None, "pages": 1}

    try:
        if filename.endswith(".txt"):
            try:
                extracted_text = content.decode("utf-8")
            except UnicodeDecodeError:
                extracted_text = content.decode("windows-1251", errors="ignore")
        elif filename.endswith(".pdf"):
            pdf_res = extract_text_from_pdf_detailed(content)
            extracted_text = str(pdf_res.get("text", ""))
            metadata = {
                "is_scanned": pdf_res.get("is_scanned", False),
                "ocr_used": pdf_res.get("ocr_used", False),
                "warning": pdf_res.get("warning"),
                "pages": pdf_res.get("pages", 0),
            }
        elif filename.endswith(".docx"):
            extracted_text = extract_text_from_docx(content)
        elif filename.endswith((".png", ".jpg", ".jpeg")):
            img_res = extract_text_from_image_detailed(content)
            extracted_text = str(img_res.get("text", ""))
            metadata = {
                "is_scanned": True,
                "ocr_used": img_res.get("ocr_used", False),
                "warning": img_res.get("warning"),
                "pages": 1,
            }
        else:
            raise HTTPException(
                status_code=400,
                detail="Формат не поддерживается. Загрузите .txt, .pdf, .docx, .png или .jpg",
            )
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.exception("Unexpected error processing file %s: %s", file.filename, e)
        raise HTTPException(status_code=500, detail="Внутренняя ошибка при обработке файла.")

    entities = analyzer.analyze(extracted_text)
    return {
        "filename": file.filename,
        "extracted_text": extracted_text,
        "length": len(extracted_text),
        "entities": entities,
        "metadata": metadata,
    }


class TextAnalyzeRequest(BaseModel):
    text: str


@app.post("/analyze-text")
def analyze_raw_text(request: TextAnalyzeRequest):
    """Принимает сырой текст напрямую и возвращает найденные сущности."""
    entities = analyzer.analyze(request.text)
    return {
        "extracted_text": request.text,
        "length": len(request.text),
        "entities": entities,
    }


class MaskRequest(BaseModel):
    text: str
    entities: List[Dict[str, Any]]
    use_context_roles: bool = True


@app.post("/mask")
def mask_document(request: MaskRequest):
    """Возвращает контекстно обезличенный текст и словарь для обратного демаскирования."""
    masked_text, mapping = masker.mask_text_with_mapping(
        request.text, request.entities, use_context_roles=request.use_context_roles
    )
    return {"masked_text": masked_text, "mapping": mapping}


class UnmaskRequest(BaseModel):
    text: str
    mapping: Dict[str, str]


@app.post("/unmask")
def unmask_document(request: UnmaskRequest):
    """Восстанавливает исходные данные по локальному словарю соответствий."""
    unmasked_text = masker.unmask_text(request.text, request.mapping)
    return {"unmasked_text": unmasked_text}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
