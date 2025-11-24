"""Vector store module for managing ChromaDB collections."""
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
import chromadb
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document

logger = logging.getLogger(__name__)


class VectorStore:
    """Manage ChromaDB vector store for PDF embeddings."""
    
    def __init__(
        self,
        persist_directory: Path,
        collection_name: str = "pdf_documents",
        embedding_model: str = "text-embedding-3-small",
    ):
        """
        Initialize vector store.
        
        Args:
            persist_directory: Directory to persist ChromaDB data
            collection_name: Name of the ChromaDB collection
            embedding_model: OpenAI embedding model to use
        """
        self.persist_directory = Path(persist_directory)
        self.persist_directory.mkdir(parents=True, exist_ok=True)
        self.collection_name = collection_name
        self.embedding_model = embedding_model
        
        # Initialize embeddings
        self.embeddings = OpenAIEmbeddings(model=embedding_model)
        
        # Initialize ChromaDB
        self.vectorstore = Chroma(
            collection_name=collection_name,
            embedding_function=self.embeddings,
            persist_directory=str(self.persist_directory),
        )
        
        logger.info(f"Initialized vector store at {persist_directory}")
    
    def add_documents(self, chunks: List[Dict[str, Any]]) -> None:
        """
        Add document chunks to the vector store.
        
        Args:
            chunks: List of chunk dictionaries with content and metadata
        """
        if not chunks:
            logger.warning("No chunks to add")
            return
        
        documents = []
        metadatas = []
        ids = []
        
        for idx, chunk in enumerate(chunks):
            doc_id = f"{chunk['file_name']}_chunk_{chunk['chunk_index']}"
            documents.append(Document(
                page_content=chunk["content"],
                metadata=chunk.get("metadata", {})
            ))
            metadatas.append(chunk.get("metadata", {}))
            ids.append(doc_id)
        
        self.vectorstore.add_documents(
            documents=documents,
            ids=ids,
        )
        
        # Chroma automatically persists, no need to call persist()
        logger.info(f"Added {len(chunks)} documents to vector store")
    
    def get_retriever(self, k: int = 5):
        """
        Get a retriever for similarity search.
        
        Args:
            k: Number of documents to retrieve
            
        Returns:
            LangChain retriever
        """
        return self.vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={"k": k}
        )
    
    def similarity_search(
        self,
        query: str,
        k: int = 5,
    ) -> List[Document]:
        """
        Perform similarity search.
        
        Args:
            query: Query string
            k: Number of results to return
            
        Returns:
            List of relevant documents
        """
        return self.vectorstore.similarity_search(query, k=k)
    
    def delete_collection(self) -> None:
        """Delete the entire collection."""
        try:
            # Get the ChromaDB client
            client = chromadb.PersistentClient(path=str(self.persist_directory))
            client.delete_collection(name=self.collection_name)
            logger.info(f"Deleted collection: {self.collection_name}")
        except Exception as e:
            logger.error(f"Error deleting collection: {e}")
            raise
    
    def get_collection_count(self) -> int:
        """Get the number of documents in the collection."""
        try:
            # Use ChromaDB client to get collection count
            client = chromadb.PersistentClient(path=str(self.persist_directory))
            collection = client.get_collection(name=self.collection_name)
            return collection.count()
        except Exception as e:
            logger.error(f"Error getting collection count: {e}")
            return 0

