# app/streamer.py

import asyncio
from typing import AsyncGenerator

async def fake_token_stream(answer: str) -> AsyncGenerator[str, None]:
    """
    Fake token-by-token streaming generator.
    Replace later with OpenAI / Groq streaming.
    """
    words = answer.split()
    for token in words:
        await asyncio.sleep(0.05)   # simulate delay
        yield f"data: {token}\n\n"
    yield "data: [END]\n\n"
