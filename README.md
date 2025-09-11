# PDF Classifier Backend (Python)

This is the backend implementation for the PDF Classifier technical task using python, a FastAPI backend for uploading, classifying, and managing PDF documents.  
It extracts key fields using **pdfplumber** + **regex**, classifies the PDF into categories,  
and stores results in an **SQLite database**.

---

## Features
- Upload PDFs via `/upload`
- Automatically extract text & classify documents
- Store metadata in SQLite
- List all uploaded documents via `/list`
- Download original files via `/download`

---
## Features
```
pdf-classifier-api/
│── main.py         # FastAPI entrypoint – defines routes (/upload, /list, /download)
│── models.py       # Pydantic models & ORM models (request/response + DB schema)
│── database.py     # SQLite connection & session management
│── utils.py        # Helper functions (PDF parsing, regex classification, etc.)
│── requirements.txt # Project dependencies
│── README.md       # Project documentation
│
└── pdfs.db         # SQLite database file (generated after running the app)
```

---

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/bruteforce55/pdf-classifier-api.git
```
### 2. Move to the project directory
```bash
cd pdf-classifier-api
```
### 3. Install dependencies
```bash
pip install -r requirements.txt
```
### To update dependencies
```bash
python.exe -m pip install --upgrade pip
```
### 4. Run the development server
```bash
uvicorn main:app --reload --port 8000
```

The app will be available at http://localhost:8000.
