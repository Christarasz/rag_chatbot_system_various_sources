"""PDF loading and text extraction"""
import PyPDF2
from pathlib import Path
from typing import List, Dict
from app.core.logging import get_logger
from app.core.exceptions import PDFProcessingError

logger = get_logger("pdf_loader")


class PDFLoader:
    """Handle PDF file loading and text extraction"""
    
    def load_pdf(self, pdf_path: Path) -> Dict[str, any]:
        """
        Load a PDF file and extract text per page
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary containing:
                - filename: Name of the file
                - pages: List of dicts with page number and text
                - total_pages: Total number of pages
                
        Raises:
            PDFProcessingError: If PDF cannot be read
        """
        try:
            logger.info(f"Loading PDF: {pdf_path.name}")
            
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                total_pages = len(pdf_reader.pages)
                
                pages = []
                for page_num, page in enumerate(pdf_reader.pages, start=1):
                    try:
                        text = page.extract_text()
                        
                        if text and text.strip():
                            pages.append({
                                "page_number": page_num,
                                "text": text.strip()
                            })
                        else:
                            logger.warning(f"Page {page_num} in {pdf_path.name} has no extractable text")
                    
                    except Exception as e:
                        logger.error(f"Error extracting page {page_num} from {pdf_path.name}: {str(e)}")
                        continue
                
                if not pages:
                    raise PDFProcessingError(f"No text could be extracted from {pdf_path.name}")
                
                logger.info(f"Successfully extracted {len(pages)}/{total_pages} pages from {pdf_path.name}")
                
                return {
                    "filename": pdf_path.name,
                    "pages": pages,
                    "total_pages": total_pages,
                    "extracted_pages": len(pages)
                }
        
        except PDFProcessingError:
            raise
        except Exception as e:
            raise PDFProcessingError(f"Failed to load PDF {pdf_path.name}: {str(e)}")
    
    def clean_text(self, text: str) -> str:
        """
        Clean extracted text
        
        Args:
            text: Raw text from PDF
            
        Returns:
            Cleaned text
        """
        # Remove excessive whitespace
        text = ' '.join(text.split())
        
        # Remove page numbers if they're on their own line
        lines = text.split('\n')
        cleaned_lines = [line for line in lines if not line.strip().isdigit()]
        
        return '\n'.join(cleaned_lines).strip()
    
    def validate_pdf(self, pdf_path: Path) -> bool:
        """
        Validate that a file is a readable PDF
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            True if valid, False otherwise
        """
        if not pdf_path.exists():
            logger.error(f"File does not exist: {pdf_path}")
            return False
        
        if pdf_path.suffix.lower() != '.pdf':
            logger.error(f"File is not a PDF: {pdf_path}")
            return False
        
        try:
            with open(pdf_path, 'rb') as file:
                PyPDF2.PdfReader(file)
            return True
        except Exception as e:
            logger.error(f"Invalid PDF file {pdf_path.name}: {str(e)}")
            return False
