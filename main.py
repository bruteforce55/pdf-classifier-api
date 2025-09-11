from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from database import Base, engine, SessionLocal
from models import PDFFile
from utils import extract_text_from_pdf, classify_document, extract_fields
import io

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # frontend origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Creatimng the DB tables
Base.metadata.create_all(bind=engine)

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/upload/")
async def upload_pdf(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files allowed")

    pdf_bytes = await file.read()
    text = extract_text_from_pdf(pdf_bytes)

    doc_type = classify_document(text)
    fields = extract_fields(text, doc_type)

    new_pdf = PDFFile(
        filename=file.filename,
        pdf_data=pdf_bytes,
        doc_type=doc_type,
        **fields
    )
    db.add(new_pdf)
    db.commit()
    db.refresh(new_pdf)

    return {
        "id": new_pdf.id,
        "filename": new_pdf.filename,
        "doc_type": new_pdf.doc_type,
        "fields": fields
    }

@app.get("/list/")
def list_pdfs(db: Session = Depends(get_db)):
    pdfs = db.query(PDFFile).all()
    return [
        {
            "id": pdf.id,
            "filename": pdf.filename,
            "doc_type": pdf.doc_type,
            "fund_id": pdf.fund_id,
            "lp_id": pdf.lp_id,
            "call_date": str(pdf.call_date) if pdf.call_date else None,
            "call_amount": pdf.call_amount,
            "currency": pdf.currency,
            "record_date": str(pdf.record_date) if pdf.record_date else None,
            "distribution_date": str(pdf.distribution_date) if pdf.distribution_date else None,
            "distribution_amount": pdf.distribution_amount,
            "taxable_income": pdf.taxable_income,
            "tax_exempt_income": pdf.tax_exempt_income,
            "capital_distribution": pdf.capital_distribution,
            "company": pdf.company,
            "valuation": pdf.valuation,
            "quarter": pdf.quarter,
            "summary": pdf.summary,
        }
        for pdf in pdfs
    ]


@app.get("/download/{pdf_id}")
def download_pdf(pdf_id: int, db: Session = Depends(get_db)):
    pdf = db.query(PDFFile).filter(PDFFile.id == pdf_id).first()
    if not pdf:
        raise HTTPException(status_code=404, detail="PDF not found")

    return StreamingResponse(io.BytesIO(pdf.pdf_data), media_type="application/pdf", headers={
        "Content-Disposition": f"attachment; filename={pdf.filename}"
    })

