"""RAG system for retrieving relevant context from vector store."""
import logging
from typing import Optional
from langchain_core.documents import Document
from vector_store import VectorStore

logger = logging.getLogger(__name__)


class RAGSystem:
    """Retrieval-Augmented Generation system."""
    
    def __init__(
        self,
        vector_store: VectorStore,
        k: int = 5,
    ):
        """
        Initialize RAG system.
        
        Args:
            vector_store: VectorStore instance
            k: Number of documents to retrieve
        """
        self.vector_store = vector_store
        self.k = k
        self.retriever = vector_store.get_retriever(k=k)
        logger.info(f"Initialized RAG system with k={k}")
    
    def rag_lookup(self, query: str) -> str:
        """
        Perform RAG lookup and return formatted context.
        
        Args:
            query: User query string
            
        Returns:
            Formatted context string for LLM injection
        """
        try:
            # Retrieve relevant documents
            docs = self.vector_store.similarity_search(query, k=self.k)
            
            if not docs:
                logger.warning(f"No relevant documents found for query: {query}")
                return "No relevant information found in the knowledge base."
            
            # Format retrieved documents into context
            context_parts = []
            for idx, doc in enumerate(docs, 1):
                source = doc.metadata.get("file_name", "Unknown")
                chunk_idx = doc.metadata.get("chunk_index", "?")
                content = doc.page_content.strip()
                
                context_parts.append(
                    f"[Document {idx} from {source}, chunk {chunk_idx}]:\n{content}\n"
                )
            
            context = "\n".join(context_parts)
            
            logger.info(f"Retrieved {len(docs)} documents for query: {query[:50]}...")
            return context
            
        except Exception as e:
            logger.error(f"Error in RAG lookup: {e}")
            return "Error retrieving information from the knowledge base."
    
    def format_context_for_llm(self, context: str) -> str:
        """
        Format context for injection into LLM chat context.
        
        Args:
            context: Raw context string
            
        Returns:
            Formatted context string
        """
        return f"""Additional information relevant to the user's query about Coach Kerr and basketball from the knowledge base:

{context}

Use this information to provide accurate and detailed answers about Coach Kerr, his coaching methods, basketball strategies, or related topics. If the information doesn't directly answer the question, say so and provide what information is available."""

