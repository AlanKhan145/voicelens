import asyncio
import logging
import threading
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from batch_asr import BatchASRConsumer
from database import close_db, init_db
from streaming_asr import StreamingASRConsumer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
START_TIME = time.time()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    streaming = StreamingASRConsumer()
    batch = BatchASRConsumer()

    async def run_streaming():
        await streaming.run()

    def run_batch():
        batch.run_sync()

    stream_task = asyncio.create_task(run_streaming())
    batch_thread = threading.Thread(target=run_batch, daemon=True)
    batch_thread.start()
    logger.info("ASR consumers started")
    try:
        yield
    finally:
        stream_task.cancel()
        try:
            await stream_task
        except asyncio.CancelledError:
            pass
        await close_db()


app = FastAPI(
    title="Voice Lens ASR Service",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict:
    return {
        "status": "healthy",
        "version": "1.0.0",
        "uptime_seconds": round(time.time() - START_TIME, 2),
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8002, reload=True)
