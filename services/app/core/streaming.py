"""Streaming response helpers."""
import asyncio
import json
from typing import Any, AsyncGenerator

from fastapi.responses import StreamingResponse


async def stream_json_lines(iterator: AsyncGenerator[dict[str, Any], None]) -> AsyncGenerator[bytes, None]:
    """Stream NDJSON (newline-delimited JSON) from an async iterator."""
    async for obj in iterator:
        yield (json.dumps(obj) + "\n").encode()


async def stream_text(iterator: AsyncGenerator[str, None]) -> AsyncGenerator[bytes, None]:
    """Stream plain text from an async iterator."""
    async for chunk in iterator:
        yield chunk.encode() if isinstance(chunk, str) else chunk


def create_sse_stream(
    iterator: AsyncGenerator[dict[str, Any] | str, None],
) -> StreamingResponse:
    """Create Server-Sent Events streaming response."""
    async def gen() -> AsyncGenerator[bytes, None]:
        async for item in iterator:
            if isinstance(item, dict):
                data = json.dumps(item)
            else:
                data = str(item)
            yield f"data: {data}\n\n".encode()
            await asyncio.sleep(0)

    return StreamingResponse(
        gen(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
