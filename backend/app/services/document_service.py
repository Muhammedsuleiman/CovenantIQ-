import pdfplumber
import logging
from typing import Optional
from pathlib import Path
import os

logger = logging.getLogger(__name__)

class DocumentService:
    """Service for extracting text from various document formats"""

    @staticmethod
    def extract_text_from_pdf(file_path: str) -> Optional[str]:
        """Extract text from a PDF file using pdfplumber."""
        try:
            text = ""
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n\n"

            logger.info(f"Successfully extracted {len(text)} characters from PDF: {file_path}")
            return text.strip()

        except Exception as e:
            logger.error(f"Error extracting text from PDF {file_path}: {e}")
            return None

    @staticmethod
    def extract_text_from_docx(file_path: str) -> Optional[str]:
        """Extract text from a DOCX file using python-docx."""
        try:
            from docx import Document

            doc = Document(file_path)
            text = "\n\n".join([paragraph.text for paragraph in doc.paragraphs if paragraph.text])

            logger.info(f"Successfully extracted {len(text)} characters from DOCX: {file_path}")
            return text.strip()

        except Exception as e:
            logger.error(f"Error extracting text from DOCX {file_path}: {e}")
            return None

    @staticmethod
    def extract_text_from_doc(file_path: str) -> Optional[str]:
        """Extract text from a legacy DOC file using textract or antiword."""
        try:
            import textract

            text = textract.process(file_path).decode('utf-8')

            logger.info(f"Successfully extracted {len(text)} characters from DOC: {file_path}")
            return text.strip()

        except Exception as e:
            logger.error(f"Error extracting text from DOC {file_path}: {e}")
            return None

    @staticmethod
    def extract_text_from_txt(file_path: str) -> Optional[str]:
        """Extract text from a plain text file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()

            logger.info(f"Successfully read {len(text)} characters from TXT: {file_path}")
            return text.strip()

        except Exception as e:
            logger.error(f"Error reading text file {file_path}: {e}")
            return None

    @staticmethod
    def extract_text_from_image(file_path: str) -> Optional[str]:
        """Extract text from an image file using OCR (pytesseract)."""
        try:
            from PIL import Image
            import pytesseract

            image = Image.open(file_path)
            text = pytesseract.image_to_string(image)

            logger.info(f"Successfully extracted {len(text)} characters from image: {file_path}")
            return text.strip()

        except Exception as e:
            logger.error(f"Error extracting text from image {file_path}: {e}")
            return None

    @staticmethod
    def extract_text(file_path: str) -> Optional[str]:
        """
        Extract text from any supported document format.

        Args:
            file_path: Path to the document file

        Returns:
            Extracted text or None if failed
        """
        file_extension = Path(file_path).suffix.lower()

        try:
            if file_extension == '.pdf':
                return DocumentService.extract_text_from_pdf(file_path)
            elif file_extension == '.docx':
                return DocumentService.extract_text_from_docx(file_path)
            elif file_extension == '.doc':
                return DocumentService.extract_text_from_doc(file_path)
            elif file_extension == '.txt':
                return DocumentService.extract_text_from_txt(file_path)
            elif file_extension in ['.jpg', '.jpeg', '.png', '.tiff', '.tif']:
                return DocumentService.extract_text_from_image(file_path)
            else:
                logger.error(f"Unsupported file type: {file_extension}")
                return None

        except Exception as e:
            logger.error(f"Error extracting text from {file_path}: {e}")
            return None

document_service = DocumentService()
