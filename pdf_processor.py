"""PDF processing module for extracting and chunking text from PDF files."""
import logging
from pathlib import Path
from typing import List, Dict, Any
import fitz  # PyMuPDF
from langchain_text_splitters import RecursiveCharacterTextSplitter

logger = logging.getLogger(__name__)


class PDFProcessor:
    """Process PDF files and extract text chunks."""
    
    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
    ):
        """
        Initialize PDF processor.
        
        Args:
            chunk_size: Maximum size of text chunks
            chunk_overlap: Overlap between chunks for context preservation
        """
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""],
        )
    
    def extract_text_from_pdf(self, pdf_path: Path) -> Dict[str, Any]:
        """
        Extract text from a PDF file.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary with text content and metadata
        """
        try:
            doc = fitz.open(pdf_path)
            text_parts = []
            page_numbers = []
            page_count = len(doc)
            
            for page_num in range(page_count):
                page = doc[page_num]
                text = page.get_text()
                if text.strip():
                    text_parts.append(text)
                    page_numbers.append(page_num + 1)
            
            full_text = "\n\n".join(text_parts)
            
            # Close document after extracting all text
            doc.close()
            
            return {
                "text": full_text,
                "page_count": page_count,
                "source_file": str(pdf_path),
                "file_name": pdf_path.name,
            }
        except Exception as e:
            logger.error(f"Error extracting text from {pdf_path}: {e}")
            raise
    
    def chunk_text(
        self,
        text: str,
        source_file: str,
        file_name: str,
    ) -> List[Dict[str, Any]]:
        """
        Split text into chunks with metadata.
        
        Args:
            text: Text content to chunk
            source_file: Path to source file
            file_name: Name of the source file
            
        Returns:
            List of chunk dictionaries with content and metadata
        """
        chunks = self.text_splitter.split_text(text)
        
        chunk_list = []
        for idx, chunk in enumerate(chunks):
            chunk_list.append({
                "content": chunk,
                "source": source_file,
                "file_name": file_name,
                "chunk_index": idx,
                "metadata": {
                    "source": source_file,
                    "file_name": file_name,
                    "chunk_index": idx,
                }
            })
        
        return chunk_list
    
    def process_pdf(self, pdf_path: Path) -> List[Dict[str, Any]]:
        """
        Process a single PDF file and return chunks.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            List of chunk dictionaries
        """
        logger.info(f"Processing PDF: {pdf_path}")
        extracted = self.extract_text_from_pdf(pdf_path)
        chunks = self.chunk_text(
            extracted["text"],
            extracted["source_file"],
            extracted["file_name"],
        )
        logger.info(f"Created {len(chunks)} chunks from {pdf_path.name}")
        return chunks
    
    def process_directory(self, directory: Path) -> List[Dict[str, Any]]:
        """
        Process all PDF files in a directory.
        
        Args:
            directory: Directory containing PDF files
            
        Returns:
            List of all chunks from all PDFs
        """
        pdf_files = list(directory.glob("*.pdf"))
        
        if not pdf_files:
            logger.warning(f"No PDF files found in {directory}")
            return []
        
        all_chunks = []
        for pdf_file in pdf_files:
            try:
                chunks = self.process_pdf(pdf_file)
                all_chunks.extend(chunks)
            except Exception as e:
                logger.error(f"Failed to process {pdf_file}: {e}")
                continue
        
        logger.info(f"Processed {len(pdf_files)} PDFs, created {len(all_chunks)} total chunks")
        return all_chunks

