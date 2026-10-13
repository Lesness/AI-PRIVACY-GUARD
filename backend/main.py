from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from pydantic import BaseModel
from typing import List, Dict, Any
from parsers.pdf_parser import extract_text_from_pdf
from parsers.docx_parser import extract_text_from_docx
from ml_core.analyzer import PrivacyAnalyzer
from ml_core.masker import PrivacyMasker

app = FastAPI(title="AI Privacy Guard API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

analyzer = PrivacyAnalyzer()
masker = PrivacyMasker()

@app.get("/")
def read_root():
    return {"status": "ok", "service": "AI Privacy Guard (LawLight)", "version": "1.0.0"}

@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """
    Принимает файл (txt, pdf, docx), извлекает текст, находит персональные данные и оценивает риски.
    """
    content = await file.read()
    filename = file.filename.lower()
    extracted_text = ""
    
    if filename.endswith(".txt"):
        try:
            extracted_text = content.decode("utf-8")
        except UnicodeDecodeError:
            extracted_text = content.decode("windows-1251", errors="ignore")
    elif filename.endswith(".pdf"):
        extracted_text = extract_text_from_pdf(content)
    elif filename.endswith(".docx"):
        extracted_text = extract_text_from_docx(content)
    else:
        raise HTTPException(status_code=400, detail="Формат не поддерживается. Загрузите .txt, .pdf или .docx")
        
    entities = analyzer.analyze(extracted_text)
    return {
        "filename": file.filename,
        "extracted_text": extracted_text,
        "length": len(extracted_text),
        "entities": entities
    }

class TextAnalyzeRequest(BaseModel):
    text: str

@app.post("/analyze-text")
def analyze_raw_text(request: TextAnalyzeRequest):
    """
    Принимает сырой текст напрямую (из буфера обмена) и возвращает найденные сущности.
    """
    entities = analyzer.analyze(request.text)
    return {
        "extracted_text": request.text,
        "length": len(request.text),
        "entities": entities
    }

class MaskRequest(BaseModel):
    text: str
    entities: List[Dict[str, Any]]

@app.post("/mask")
def mask_document(request: MaskRequest):
    """
    Принимает оригинальный текст и выбранные сущности, возвращает контекстно деперсонализированный текст.
    """
    masked_text = masker.mask_text(request.text, request.entities)
    return {"masked_text": masked_text}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
