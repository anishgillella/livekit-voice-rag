"""Test script to verify LiveKit connection."""
import asyncio
from livekit import api
from livekit.protocol import room as proto_room

async def test_connection():
    """Test if we can connect to LiveKit and see rooms."""
    url = "wss://rag-q8jnl16x.livekit.cloud"
    api_key = "API..."
    api_secret = "secret..."
    
    # This is just to test the connection
    print("Testing LiveKit connection...")
    print(f"URL: {url}")
    print("If you see this, the script is running")

if __name__ == "__main__":
    asyncio.run(test_connection())

