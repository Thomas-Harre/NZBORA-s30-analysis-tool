"""PDF text extraction with OCR fallback for legal documents."""
import fitz  # PyMuPDF
import pytesseract
from PIL import Image
import io
import logging
from typing import Optional
import os

logger = logging.getLogger(__name__)

class PDFExtractor:
    """Handles PDF text extraction with OCR fallback capabilities."""
    
    def __init__(self, ocr_enabled: bool = True, ocr_language: str = "eng"):
        self.ocr_enabled = ocr_enabled
        self.ocr_language = ocr_language
        
    def extract_text(self, pdf_path: str) -> Optional[str]:
        """
        Extract text from PDF file with OCR fallback.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Extracted text as string, or None if extraction fails
        """
        if not os.path.exists(pdf_path):
            logger.error(f"PDF file not found: {pdf_path}")
            return None
            
        try:
            # First attempt: Direct text extraction
            text = self._extract_direct_text(pdf_path)
            
            # If direct extraction yields minimal text, try OCR
            if text and len(text.strip()) > 100:
                logger.info(f"Successfully extracted text directly from {pdf_path}")
                return text
            elif self.ocr_enabled:
                logger.info(f"Direct text extraction yielded minimal content, attempting OCR for {pdf_path}")
                ocr_text = self._extract_with_ocr(pdf_path)
                if ocr_text:
                    return ocr_text
                    
            return text if text else None
            
        except Exception as e:
            logger.error(f"Error extracting text from {pdf_path}: {str(e)}")
            return None
    
    def _extract_direct_text(self, pdf_path: str) -> str:
        """Extract text directly from PDF using PyMuPDF."""
        text = ""
        
        with fitz.open(pdf_path) as doc:
            for page_num in range(len(doc)):
                page = doc[page_num]
                page_text = page.get_text()
                text += page_text + "\n"
                
        return text.strip()
    
    def _extract_with_ocr(self, pdf_path: str) -> Optional[str]:
        """Extract text using OCR on PDF pages converted to images."""
        if not self.ocr_enabled:
            return None
            
        try:
            text = ""
            
            with fitz.open(pdf_path) as doc:
                for page_num in range(min(len(doc), 50)):  # Limit to first 50 pages for performance
                    page = doc[page_num]
                    
                    # Convert page to image
                    mat = fitz.Matrix(2.0, 2.0)  # 2x zoom for better OCR accuracy
                    pix = page.get_pixmap(matrix=mat)
                    img_data = pix.tobytes("png")
                    
                    # Convert to PIL Image
                    image = Image.open(io.BytesIO(img_data))
                    
                    # Perform OCR
                    page_text = pytesseract.image_to_string(
                        image, 
                        lang=self.ocr_language,
                        config='--psm 6'  # Assume uniform block of text
                    )
                    
                    text += page_text + "\n"
                    
            return text.strip() if text.strip() else None
            
        except Exception as e:
            logger.error(f"OCR extraction failed for {pdf_path}: {str(e)}")
            return None
    
    def get_document_info(self, pdf_path: str) -> dict:
        """Extract basic document metadata."""
        try:
            with fitz.open(pdf_path) as doc:
                metadata = doc.metadata
                return {
                    "page_count": len(doc),
                    "title": metadata.get("title", ""),
                    "author": metadata.get("author", ""),
                    "subject": metadata.get("subject", ""),
                    "creation_date": metadata.get("creationDate", ""),
                    "file_size": os.path.getsize(pdf_path)
                }
        except Exception as e:
            logger.error(f"Error getting document info for {pdf_path}: {str(e)}")
            return {"error": str(e)}
    
    def validate_pdf(self, pdf_path: str) -> bool:
        """Check if PDF file is valid and readable."""
        try:
            with fitz.open(pdf_path) as doc:
                # Try to access first page
                if len(doc) > 0:
                    doc[0].get_text()
                    return True
                return False
        except Exception:
            return False
