# Development Challenges

## LangChain Import Errors
We encountered deprecation warnings and import errors as LangChain restructured their packages. Fixed by updating imports from `langchain.text_splitter` to `langchain_text_splitters`, `langchain.schema` to `langchain_core.documents`, and using `langchain_chroma` instead of the deprecated `Chroma` class.

## LiveKit Agents API Changes
The `VoiceAssistant` class import path changed and the base class structure evolved. Resolved by updating imports to use `livekit.agents.voice.Agent` as the base class and ensuring the `instructions` parameter was properly passed to the parent constructor.

## ElevenLabs TTS Configuration
Initial TTS failures were caused by incorrect API key handling and model configuration. Fixed by setting the `ELEVEN_API_KEY` environment variable at module level, using the correct `voice_id` parameter instead of `voice`, and switching to the more stable `eleven_flash_v2_5` model with appropriate streaming latency settings.

## Frontend Audio Capture Issues
The frontend wasn't capturing microphone audio reliably. Solved by adding explicit `MicrophonePublisher` component, ensuring microphone permissions were requested, and properly handling track publication/subscription events with comprehensive logging for debugging.

## Multiple Worker Registration
Each agent restart created a new LiveKit Cloud worker, leading to 26+ registered workers and unpredictable assignment behavior. Mitigated by using graceful shutdown (Ctrl+C) instead of force-killing processes, and understanding that workers auto-disconnect after 30-60 seconds when their local processes terminate.

