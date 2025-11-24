"""Script to ingest PDF files into ChromaDB vector store."""
import logging
import sys
from pathlib import Path
from config import Config
from pdf_processor import PDFProcessor
from vector_store import VectorStore

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def main():
    """Main function to ingest PDFs."""
    try:
        # Validate configuration
        Config.validate()
        
        # Get PDF data directory
        pdf_dir = Config.get_pdf_data_dir()
        
        if not pdf_dir.exists():
            logger.error(f"PDF data directory does not exist: {pdf_dir}")
            logger.info(f"Creating directory: {pdf_dir}")
            pdf_dir.mkdir(parents=True, exist_ok=True)
        
        # Check for PDF files
        pdf_files = list(pdf_dir.glob("*.pdf"))
        if not pdf_files:
            logger.warning(f"No PDF files found in {pdf_dir}")
            logger.info("Please add PDF files to the data directory and try again.")
            return
        
        logger.info(f"Found {len(pdf_files)} PDF file(s) to process")
        
        # Initialize PDF processor
        processor = PDFProcessor(
            chunk_size=1000,
            chunk_overlap=200,
        )
        
        # Initialize vector store
        chroma_path = Config.get_chroma_db_path()
        vector_store = VectorStore(
            persist_directory=chroma_path,
            collection_name="pdf_documents",
        )
        
        # Check if collection already has documents
        existing_count = vector_store.get_collection_count()
        if existing_count > 0:
            logger.warning(f"Vector store already contains {existing_count} documents")
            response = input("Do you want to delete existing documents and start fresh? (y/n): ")
            if response.lower() == 'y':
                vector_store.delete_collection()
                # Reinitialize vector store
                vector_store = VectorStore(
                    persist_directory=chroma_path,
                    collection_name="pdf_documents",
                )
                logger.info("Deleted existing collection")
            else:
                logger.info("Keeping existing documents and adding new ones")
        
        # Process all PDFs
        all_chunks = processor.process_directory(pdf_dir)
        
        if not all_chunks:
            logger.error("No chunks were created from PDFs")
            return
        
        # Add chunks to vector store
        logger.info(f"Adding {len(all_chunks)} chunks to vector store...")
        vector_store.add_documents(all_chunks)
        
        # Verify ingestion
        final_count = vector_store.get_collection_count()
        logger.info(f"Successfully ingested PDFs. Vector store now contains {final_count} documents")
        
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        logger.error("Please check your .env file and ensure all required variables are set.")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Error during PDF ingestion: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()

