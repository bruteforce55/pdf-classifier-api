from sqlalchemy import Column, Integer, String, LargeBinary, Float, Date
from database import Base

class PDFFile(Base):
    __tablename__ = "pdfs"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, index=True)
    doc_type = Column(String, index=True)
    fund_id = Column(String, nullable=True)
    lp_id = Column(String, nullable=True)
    call_date = Column(Date, nullable=True)
    call_amount = Column(Float, nullable=True)
    distribution_date = Column(Date, nullable=True)
    distribution_amount = Column(Float, nullable=True)
    currency = Column(String, nullable=True)
    pdf_data = Column(LargeBinary)
