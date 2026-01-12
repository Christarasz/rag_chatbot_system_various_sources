"""
Universal Document Loader
Supports: PDF, Word, Excel, CSV, Text, PowerPoint
"""
from pathlib import Path
from typing import Dict, List, Optional
import io
from app.core.logging import get_logger
from app.core.exceptions import PDFProcessingError

logger = get_logger("document_loader")


class UniversalDocumentLoader:
    """Load and extract text from various document formats"""
    
    SUPPORTED_EXTENSIONS = {
        '.pdf': 'PDF Document',
        '.docx': 'Word Document',
        '.doc': 'Word Document (Legacy)',
        '.xlsx': 'Excel Spreadsheet',
        '.xls': 'Excel Spreadsheet (Legacy)',
        '.csv': 'CSV File',
        '.txt': 'Text File',
        '.md': 'Markdown File',
        '.pptx': 'PowerPoint Presentation',
        '.ppt': 'PowerPoint Presentation (Legacy)'
    }
    
    def __init__(self):
        logger.info("UniversalDocumentLoader initialized")
        logger.info(f"Supported formats: {', '.join(self.SUPPORTED_EXTENSIONS.keys())}")
    
    def is_supported(self, file_path: str) -> bool:
        """Check if file type is supported"""
        ext = Path(file_path).suffix.lower()
        return ext in self.SUPPORTED_EXTENSIONS
    
    def get_file_type(self, file_path: str) -> str:
        """Get human-readable file type"""
        ext = Path(file_path).suffix.lower()
        return self.SUPPORTED_EXTENSIONS.get(ext, "Unknown")
    
    def load_document(self, file_path: str) -> Dict[str, any]:
        """
        Load document and extract text
        
        Args:
            file_path: Path to document file
            
        Returns:
            Dictionary with text and metadata
            
        Raises:
            PDFProcessingError: If document cannot be loaded
        """
        file_path = Path(file_path)
        extension = file_path.suffix.lower()
        
        if not self.is_supported(file_path):
            raise PDFProcessingError(
                f"Unsupported file type: {extension}. "
                f"Supported: {', '.join(self.SUPPORTED_EXTENSIONS.keys())}"
            )
        
        logger.info(f"Loading {self.get_file_type(file_path)}: {file_path.name}")
        
        try:
            # Route to appropriate loader
            if extension == '.pdf':
                return self._load_pdf(file_path)
            elif extension in ['.docx', '.doc']:
                return self._load_word(file_path)
            elif extension in ['.xlsx', '.xls']:
                return self._load_excel(file_path)
            elif extension == '.csv':
                return self._load_csv(file_path)
            elif extension in ['.txt', '.md']:
                return self._load_text(file_path)
            elif extension in ['.pptx', '.ppt']:
                return self._load_powerpoint(file_path)
            else:
                raise PDFProcessingError(f"No loader implemented for {extension}")
        
        except Exception as e:
            logger.error(f"Error loading {file_path.name}: {str(e)}")
            raise PDFProcessingError(f"Failed to load {file_path.name}: {str(e)}")
    
    def _load_pdf(self, file_path: Path) -> Dict:
        """Load PDF file"""
        try:
            import PyPDF2
            
            text_by_page = {}
            full_text = []
            
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                num_pages = len(pdf_reader.pages)
                
                for page_num in range(num_pages):
                    page = pdf_reader.pages[page_num]
                    text = page.extract_text()
                    
                    if text and text.strip():
                        text_by_page[page_num + 1] = text
                        full_text.append(text)
            
            combined_text = "\n\n".join(full_text)
            
            if not combined_text.strip():
                raise PDFProcessingError("No text could be extracted from PDF")
            
            logger.info(f"Extracted {len(combined_text)} characters from {num_pages} pages")
            
            return {
                "text": combined_text,
                "text_by_page": text_by_page,
                "num_pages": num_pages,
                "file_type": "pdf",
                "file_name": file_path.name
            }
        
        except Exception as e:
            raise PDFProcessingError(f"PDF loading failed: {str(e)}")
    
    def _load_word(self, file_path: Path) -> Dict:
        """Load Word document (.docx, .doc)"""
        try:
            from docx import Document
            
            # For .doc files, try docx first (works for .docx)
            if file_path.suffix.lower() == '.doc':
                logger.warning(f".doc format may have limited support. Consider converting to .docx")
            
            doc = Document(file_path)
            
            # Extract text from paragraphs
            paragraphs = []
            for para in doc.paragraphs:
                if para.text.strip():
                    paragraphs.append(para.text)
            
            # Extract text from tables
            tables_text = []
            for table in doc.tables:
                for row in table.rows:
                    row_text = " | ".join([cell.text.strip() for cell in row.cells if cell.text.strip()])
                    if row_text:
                        tables_text.append(row_text)
            
            # Combine all text
            full_text = "\n\n".join(paragraphs)
            if tables_text:
                full_text += "\n\n=== Tables ===\n\n" + "\n".join(tables_text)
            
            if not full_text.strip():
                raise PDFProcessingError("No text could be extracted from Word document")
            
            logger.info(f"Extracted {len(full_text)} characters from Word document")
            
            return {
                "text": full_text,
                "text_by_page": {1: full_text},  # Word doesn't have clear pages
                "num_pages": 1,
                "file_type": "word",
                "file_name": file_path.name,
                "num_paragraphs": len(paragraphs),
                "num_tables": len(doc.tables)
            }
        
        except Exception as e:
            raise PDFProcessingError(f"Word document loading failed: {str(e)}")
    
    def _load_excel(self, file_path: Path) -> Dict:
        """Load Excel spreadsheet (.xlsx, .xls)"""
        try:
            import pandas as pd
            
            # Read all sheets
            excel_file = pd.ExcelFile(file_path)
            all_text = []
            
            for sheet_name in excel_file.sheet_names:
                df = pd.read_excel(file_path, sheet_name=sheet_name)
                
                # Convert dataframe to text
                sheet_text = f"=== Sheet: {sheet_name} ===\n\n"
                
                # Add column headers
                sheet_text += " | ".join(str(col) for col in df.columns) + "\n"
                sheet_text += "-" * 80 + "\n"
                
                # Add data rows
                for _, row in df.iterrows():
                    row_text = " | ".join(str(val) if pd.notna(val) else "" for val in row)
                    if row_text.strip():
                        sheet_text += row_text + "\n"
                
                all_text.append(sheet_text)
            
            full_text = "\n\n".join(all_text)
            
            if not full_text.strip():
                raise PDFProcessingError("No data could be extracted from Excel file")
            
            logger.info(f"Extracted {len(full_text)} characters from {len(excel_file.sheet_names)} sheets")
            
            return {
                "text": full_text,
                "text_by_page": {1: full_text},
                "num_pages": len(excel_file.sheet_names),
                "file_type": "excel",
                "file_name": file_path.name,
                "num_sheets": len(excel_file.sheet_names)
            }
        
        except Exception as e:
            raise PDFProcessingError(f"Excel loading failed: {str(e)}")
    
    def _load_csv(self, file_path: Path) -> Dict:
        """Load CSV file"""
        try:
            import pandas as pd
            
            # Try to read with automatic encoding detection
            df = pd.read_csv(file_path, encoding='utf-8')
            
            # Convert to text
            text = "=== CSV Data ===\n\n"
            
            # Add column headers
            text += " | ".join(str(col) for col in df.columns) + "\n"
            text += "-" * 80 + "\n"
            
            # Add data rows
            for _, row in df.iterrows():
                row_text = " | ".join(str(val) if pd.notna(val) else "" for val in row)
                if row_text.strip():
                    text += row_text + "\n"
            
            if not text.strip():
                raise PDFProcessingError("No data could be extracted from CSV file")
            
            logger.info(f"Extracted {len(text)} characters from CSV ({len(df)} rows)")
            
            return {
                "text": text,
                "text_by_page": {1: text},
                "num_pages": 1,
                "file_type": "csv",
                "file_name": file_path.name,
                "num_rows": len(df),
                "num_columns": len(df.columns)
            }
        
        except Exception as e:
            raise PDFProcessingError(f"CSV loading failed: {str(e)}")
    
    def _load_text(self, file_path: Path) -> Dict:
        """Load plain text file (.txt, .md)"""
        try:
            import chardet
            
            # Detect encoding
            with open(file_path, 'rb') as file:
                raw_data = file.read()
                result = chardet.detect(raw_data)
                encoding = result['encoding'] or 'utf-8'
            
            # Read with detected encoding
            with open(file_path, 'r', encoding=encoding, errors='ignore') as file:
                text = file.read()
            
            if not text.strip():
                raise PDFProcessingError("Text file is empty")
            
            logger.info(f"Extracted {len(text)} characters from text file")
            
            return {
                "text": text,
                "text_by_page": {1: text},
                "num_pages": 1,
                "file_type": "text",
                "file_name": file_path.name,
                "encoding": encoding
            }
        
        except Exception as e:
            raise PDFProcessingError(f"Text file loading failed: {str(e)}")
    
    def _load_powerpoint(self, file_path: Path) -> Dict:
        """Load PowerPoint presentation (.pptx, .ppt)"""
        try:
            from pptx import Presentation
            
            if file_path.suffix.lower() == '.ppt':
                logger.warning(".ppt format has limited support. Consider converting to .pptx")
            
            prs = Presentation(file_path)
            
            slides_text = []
            for i, slide in enumerate(prs.slides, 1):
                slide_text = f"=== Slide {i} ===\n\n"
                
                # Extract text from shapes
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        slide_text += shape.text + "\n"
                
                if slide_text.strip() != f"=== Slide {i} ===\n\n":
                    slides_text.append(slide_text)
            
            full_text = "\n\n".join(slides_text)
            
            if not full_text.strip():
                raise PDFProcessingError("No text could be extracted from PowerPoint")
            
            logger.info(f"Extracted {len(full_text)} characters from {len(slides_text)} slides")
            
            return {
                "text": full_text,
                "text_by_page": {i+1: text for i, text in enumerate(slides_text)},
                "num_pages": len(slides_text),
                "file_type": "powerpoint",
                "file_name": file_path.name,
                "num_slides": len(prs.slides)
            }
        
        except Exception as e:
            raise PDFProcessingError(f"PowerPoint loading failed: {str(e)}")


# Global loader instance
universal_loader = UniversalDocumentLoader()
