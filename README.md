# LiveKit Voice Agent RAG - Coach Kerr Edition

A voice agent built with LiveKit that can answer questions about Coach Steve Kerr and basketball coaching using Retrieval-Augmented Generation (RAG). The system uses state-of-the-art STT (Deepgram) and TTS (ElevenLabs) for natural voice interactions.

This specific implementation is configured to answer questions about Coach Steve Kerr's coaching philosophy, strategies, career, and basketball insights based on the "Coach Kerr.pdf" document.

## Features

- **Real-time Voice Interaction**: Uses LiveKit for real-time audio communication
- **SOTA STT**: Deepgram Nova-2 for accurate, low-latency speech recognition
- **SOTA TTS**: ElevenLabs Turbo v2.5 for natural, expressive voice synthesis
- **RAG System**: Retrieves relevant context from PDF documents using ChromaDB
- **LangChain Integration**: Uses LangChain for document processing and retrieval
- **PDF Processing**: Extracts and chunks text from PDF files with metadata
- **Modern Web Frontend**: Next.js frontend with audio visualization and live transcription

## Architecture

1. **PDF Processing**: Extracts text from PDFs and splits into chunks
2. **Vector Store**: Stores embeddings in ChromaDB using OpenAI embeddings
3. **RAG System**: Retrieves relevant context based on user queries
4. **Voice Agent**: Handles real-time voice communication with RAG integration
5. **LiveKit Integration**: Uses AgentServer for managing voice sessions

## Prerequisites

- Python 3.9 or higher
- OpenAI API key (for embeddings and LLM)
- Deepgram API key (for STT)
- ElevenLabs API key (for TTS)
- LiveKit server URL and credentials

## Installation

1. Clone the repository and navigate to the project directory:
```bash
cd "Voice Agent RAG"
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
```

Edit `.env` and add your API keys:
- `OPENAI_API_KEY`: Your OpenAI API key
- `DEEPGRAM_API_KEY`: Your Deepgram API key
- `ELEVENLABS_API_KEY`: Your ElevenLabs API key
- `LIVEKIT_URL`: Your LiveKit server URL
- `LIVEKIT_API_KEY`: Your LiveKit API key
- `LIVEKIT_API_SECRET`: Your LiveKit API secret

## Usage

### 1. Ingest PDF Documents

The "Coach Kerr.pdf" file is already in the `data/` directory. Run the ingestion script to process it:

```bash
python ingest_pdfs.py
```

This will:
- Extract text from the Coach Kerr PDF
- Split text into chunks
- Generate embeddings using OpenAI
- Store embeddings in ChromaDB

The agent will be ready to answer questions about Coach Kerr's coaching philosophy, basketball strategies, and career.

### 2. Start the Voice Agent

Run the main application:

```bash
python main.py dev
```

The agent will:
- Connect to your LiveKit server
- Load the vector store with Coach Kerr information
- Start listening for voice input
- Answer questions about Coach Kerr, his coaching methods, basketball strategies, and career

### 3. Start the Web Frontend (Optional)

The project includes a modern Next.js frontend for a better user experience:

```bash
cd frontend
./setup-env.sh  # Sets up environment variables from parent .env
npm run dev
```

Then open [http://localhost:3000](http://localhost:3000) in your browser.

**Alternative**: You can also use the [LiveKit Agents Playground](https://agents-playground.livekit.io) to test your agent without the custom frontend.

## Project Structure

```
.
├── requirements.txt          # Python dependencies
├── .env.example             # Environment variables template
├── README.md                # This file
├── config.py                # Configuration management
├── pdf_processor.py         # PDF text extraction and chunking
├── vector_store.py          # ChromaDB vector store management
├── rag_system.py            # RAG retrieval system
├── voice_agent.py           # Voice assistant with RAG
├── main.py                  # Main application entry point
├── ingest_pdfs.py           # PDF ingestion script
└── data/                    # Directory for PDF files
```

## Configuration

The application uses environment variables for configuration. See `.env.example` for all available options.

### Key Configuration Options

- `CHROMA_DB_PATH`: Path where ChromaDB stores its data (default: `./chroma_db`)
- `PDF_DATA_DIR`: Directory containing PDF files (default: `./data`)

## How It Works

1. **PDF Ingestion**: The Coach Kerr PDF is processed and its content is stored as embeddings in ChromaDB
2. **Voice Input**: User speaks a question about Coach Kerr or basketball, which is transcribed by Deepgram STT
3. **RAG Retrieval**: The transcribed query is used to retrieve relevant context about Coach Kerr from the vector store
4. **Context Injection**: Retrieved context is injected into the LLM's chat context with basketball/coaching context
5. **Response Generation**: GPT-4o Mini generates a conversational response about Coach Kerr using the retrieved context
6. **Voice Output**: The response is converted to speech using ElevenLabs TTS and played back

## Adding New PDFs

1. Place new PDF files in the `data/` directory
2. Run `python ingest_pdfs.py` to process and add them to the vector store
3. The agent will automatically use the new documents in future queries

**Note**: The current implementation is optimized for Coach Kerr content. If adding different types of documents, you may want to update the system prompts in `main.py` to reflect the new domain.

## Troubleshooting

### Vector Store is Empty
If you see "Vector store is empty" error:
- Make sure you've run `ingest_pdfs.py` first
- Check that PDF files exist in the `data/` directory
- Verify that the `CHROMA_DB_PATH` is correct

### API Key Errors
- Ensure all required API keys are set in your `.env` file
- Verify that your API keys are valid and have sufficient credits

### LiveKit Connection Issues
- Check that `LIVEKIT_URL`, `LIVEKIT_API_KEY`, and `LIVEKIT_API_SECRET` are correct
- Ensure your LiveKit server is running and accessible

## LiveKit Documentation MCP Server

This project uses LiveKit, which provides an MCP (Model Context Protocol) server for AI coding assistants. To enable LiveKit documentation access in your AI assistant:

1. **Install the MCP Server**: See [AGENTS.md](./AGENTS.md) for installation instructions
2. **Configuration**: Add the following to your MCP config:
   ```json
   {
     "livekit-docs": {
       "url": "https://docs.livekit.io/mcp"
     }
   }
   ```

For more details, see [AGENTS.md](./AGENTS.md) or visit https://docs.livekit.io/mcp

## License

This project is provided as-is for educational and development purposes.

