from sqlalchemy import Column, Integer, String, LargeBinary, Float, Date
from database import Base

class PDFFile(Base):
    __tablename__ = "pdfs"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, index=True)
    doc_type = Column(String, index=True)
    pdf_data = Column(LargeBinary)

    # Capital Call
    fund_id = Column(String, nullable=True)
    lp_id = Column(String, nullable=True)
    call_date = Column(Date, nullable=True)
    call_amount = Column(Float, nullable=True)
    due_date = Column(Date, nullable=True)
    currency = Column(String, nullable=True)

    # Distribution
    record_date = Column(Date, nullable=True)
    distribution_date = Column(Date, nullable=True)
    distribution_amount = Column(Float, nullable=True)
    taxable_income = Column(Float, nullable=True)
    tax_exempt_income = Column(Float, nullable=True)
    capital_distribution = Column(Float, nullable=True)

    # Valuation
    company = Column(String, nullable=True)
    valuation = Column(Float, nullable=True)

    # Quarterly
    quarter = Column(String, nullable=True)
    summary = Column(String, nullable=True)
