"""Main application entry point for LiveKit voice agent."""
import asyncio
import logging
import os
from livekit import agents, rtc
from livekit.agents import AgentServer, JobContext, llm, AgentSession
from livekit.plugins import deepgram, elevenlabs, openai, silero
from config import Config
from vector_store import VectorStore
from rag_system import RAGSystem
from voice_agent import RAGVoiceAssistant

# Set ElevenLabs API key in environment early (plugin checks ELEVEN_API_KEY)
if Config.ELEVENLABS_API_KEY:
    os.environ["ELEVEN_API_KEY"] = Config.ELEVENLABS_API_KEY

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Initialize agent server
server = AgentServer()


@server.rtc_session()
async def entrypoint(ctx: JobContext):
    """Entrypoint for LiveKit RTC sessions."""
    logger.info("=" * 50)
    logger.info("Starting RTC session - User connected!")
    logger.info(f"Room: {ctx.room.name}")
    logger.info("=" * 50)
    
    # Validate configuration
    try:
        Config.validate()
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        return
    
    # Initialize vector store
    chroma_path = Config.get_chroma_db_path()
    vector_store = VectorStore(
        persist_directory=chroma_path,
        collection_name="pdf_documents",
    )
    
    # Check if vector store has documents
    doc_count = vector_store.get_collection_count()
    if doc_count == 0:
        logger.warning("Vector store is empty. Please run ingest_pdfs.py first to process the Coach Kerr PDF.")
        await ctx.room.local_participant.publish_data(
            "Vector store is empty. Please run ingest_pdfs.py first to process the Coach Kerr PDF.",
            topic="error",
        )
        return
    
    logger.info(f"Vector store loaded with {doc_count} documents")
    
    # Initialize RAG system
    rag_system = RAGSystem(vector_store, k=5)
    
    # Create initial chat context
    initial_ctx = llm.ChatContext()
    initial_ctx.add_message(
        role="system",
        content=(
            "You are a knowledgeable voice AI assistant specializing in basketball coaching "
            "and specifically information about Coach Steve Kerr. "
            "You have access to a knowledge base containing detailed information about Coach Kerr's "
            "coaching philosophy, strategies, career, and basketball insights. "
            "When answering questions, use the provided context from the knowledge base to give "
            "accurate and detailed answers about Coach Kerr, his coaching methods, basketball strategies, "
            "and related topics. Be conversational, engaging, and speak naturally as if discussing "
            "basketball with a friend. If the information isn't in the provided context, say so clearly."
        ),
    )
    
    # Initialize VAD
    vad = silero.VAD.load()
    
    # Create RAG voice assistant
    assistant = RAGVoiceAssistant(
        rag_system=rag_system,
        chat_ctx=initial_ctx,
    )
    
    # Create agent session
    session = AgentSession(
        vad=vad,
        stt=deepgram.STT(model="nova-2"),
        llm=openai.LLM(model="gpt-4o-mini"),
        tts=elevenlabs.TTS(
            model="eleven_flash_v2_5",  # Use default model (more stable)
            voice_id="EXAVITQu4vr4xnSDxMaL",  # Default voice
            # Don't pass api_key - let it use ELEVEN_API_KEY from environment
            streaming_latency=3,  # Default latency for better stability
        ),
    )
    
    # Start the session (this connects to the room automatically)
    logger.info("Starting agent session...")
    
    # Log remote participants before starting
    logger.info(f"Remote participants before start: {len(ctx.room.remote_participants)}")
    for participant in ctx.room.remote_participants.values():
        audio_track_count = sum(1 for tp in participant.track_publications.values() if tp.kind == rtc.TrackKind.KIND_AUDIO)
        logger.info(f"  - Remote participant: {participant.identity}, audio tracks: {audio_track_count}")
    
    await session.start(
        room=ctx.room,
        agent=assistant,
    )
    logger.info(f"Agent session started! Participant: {ctx.room.local_participant.identity}")
    
    # Log remote participants after starting
    logger.info(f"Remote participants after start: {len(ctx.room.remote_participants)}")
    for participant in ctx.room.remote_participants.values():
        logger.info(f"  - Remote participant: {participant.identity}")
        # Use track_publications and filter for audio tracks
        for track_pub in participant.track_publications.values():
            if track_pub.kind == rtc.TrackKind.KIND_AUDIO:
                logger.info(f"    - Audio track: {track_pub.sid}, subscribed: {track_pub.subscribed}")
    
    # Set up listener for when remote participants join or publish tracks
    @ctx.room.on("participant_connected")
    def on_participant_connected(participant):
        logger.info(f"Participant connected: {participant.identity}")
    
    @ctx.room.on("track_published")
    def on_track_published(publication, participant):
        logger.info(f"Track published by {participant.identity}: {publication.kind} - {publication.sid}")
        if publication.kind == "audio":
            logger.info(f"  Audio track published! Subscribed: {publication.subscribed}")
    
    @ctx.room.on("track_subscribed")
    def on_track_subscribed(track, publication, participant):
        logger.info(f"Track subscribed from {participant.identity}: {publication.kind} - {publication.sid}")
        if publication.kind == "audio":
            logger.info(f"  ✅ Audio track subscribed and ready for STT!")
    
    # Wait a moment for connection to stabilize
    await asyncio.sleep(1.0)
    
    # Generate initial greeting
    logger.info("Generating initial greeting...")
    try:
        await session.generate_reply(
            instructions=(
                "Greet the user warmly and let them know you're ready to answer questions "
                "about Coach Steve Kerr, his coaching philosophy, basketball strategies, and career. "
                "Be enthusiastic and conversational about basketball."
            ),
        )
        logger.info("Greeting generated successfully")
    except Exception as e:
        logger.error(f"Error generating greeting: {e}", exc_info=True)
    
    logger.info("Voice agent session started successfully")


if __name__ == "__main__":
    # Run the agent server
    agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))

