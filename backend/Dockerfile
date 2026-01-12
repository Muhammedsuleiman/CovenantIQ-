FROM python:3.11-slim

WORKDIR /app

# Install system dependencies for document processing
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    tesseract-ocr \
    tesseract-ocr-eng \
    antiword \
    poppler-utils \
    libmagic1 \
    swig \
    libpulse-dev \
    && rm -rf /var/lib/apt/lists/*
# Dependencies explanation:
# - tesseract-ocr, tesseract-ocr-eng: OCR for image processing (pytesseract)
# - antiword: Extract text from legacy .doc files (textract)
# - poppler-utils: PDF utilities for textract
# - libmagic1: File type detection for textract
# - swig, libpulse-dev: Build dependencies for textract

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY app/ ./app/

# Create uploads directory
RUN mkdir -p uploads

# Expose port (Railway will set PORT env var)
EXPOSE 8000

# Run application
CMD uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
