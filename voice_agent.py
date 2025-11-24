"""Voice agent with RAG capabilities."""
import logging
from livekit.agents import llm, voice
from livekit.plugins import deepgram, elevenlabs, openai, silero
from rag_system import RAGSystem

logger = logging.getLogger(__name__)


class RAGVoiceAssistant(voice.Agent):
    """Voice assistant with RAG capabilities for PDF question answering."""
    
    def __init__(
        self,
        rag_system: RAGSystem,
        chat_ctx: llm.ChatContext,
        instructions: str = "",
        *args,
        **kwargs,
    ):
        """
        Initialize RAG voice assistant.
        
        Args:
            rag_system: RAGSystem instance for retrieving context
            chat_ctx: Initial chat context
            instructions: Instructions for the agent (optional, can be in chat_ctx)
        """
        self.rag_system = rag_system
        # Extract instructions from chat_ctx if not provided
        if not instructions:
            # Try to get system message from chat_ctx
            for item in chat_ctx.items:
                if hasattr(item, 'role') and item.role == 'system':
                    if hasattr(item, 'content'):
                        instructions = str(item.content)
                        break
        
        # Default instructions if none found
        if not instructions:
            instructions = (
                "You are a knowledgeable voice AI assistant specializing in basketball coaching "
                "and specifically information about Coach Steve Kerr. "
                "You have access to a knowledge base containing detailed information about Coach Kerr's "
                "coaching philosophy, strategies, career, and basketball insights. "
                "When answering questions, use the provided context from the knowledge base to give "
                "accurate and detailed answers about Coach Kerr, his coaching methods, basketball strategies, "
                "and related topics. Be conversational, engaging, and speak naturally as if discussing "
                "basketball with a friend. If the information isn't in the provided context, say so clearly."
            )
        
        super().__init__(chat_ctx=chat_ctx, instructions=instructions, *args, **kwargs)
    
    async def on_user_turn_completed(
        self,
        turn_ctx: llm.ChatContext,
        new_message: llm.ChatMessage,
    ) -> None:
        """
        Hook called when user completes a turn.
        Performs RAG lookup and injects context into chat context.
        
        Args:
            turn_ctx: Chat context for the turn
            new_message: The user's completed message
        """
        try:
            # Extract user's query - try both property and method access
            if hasattr(new_message, 'text_content'):
                # Try as method first
                try:
                    user_query = new_message.text_content()
                except TypeError:
                    # If it's a property, access directly
                    user_query = new_message.text_content
            elif hasattr(new_message, 'content'):
                user_query = str(new_message.content)
            else:
                logger.warning("Could not extract text from message")
                return
            
            if not user_query or not user_query.strip():
                logger.warning("Empty user query, skipping RAG lookup")
                return
            
            logger.info(f"User query: {user_query}")
            
            # Perform RAG lookup
            rag_context = self.rag_system.rag_lookup(user_query)
            
            # Format context for LLM
            formatted_context = self.rag_system.format_context_for_llm(rag_context)
            
            # Inject context into chat context before LLM generates response
            turn_ctx.add_message(
                role="assistant",
                content=formatted_context,
            )
            
            logger.info("RAG context injected into chat context")
            
        except Exception as e:
            logger.error(f"Error in on_user_turn_completed: {e}")
            # Don't fail the turn, just log the error

