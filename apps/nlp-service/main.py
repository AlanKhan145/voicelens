import logging
import threading
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from elasticsearch_client import ensure_index
from kafka_handler import NLPKafkaHandler

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
START_TIME = time.time()


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        ensure_index()
    except Exception as e:
        logger.warning("Elasticsearch index init: %s", e)
    handler = NLPKafkaHandler()
    thread = threading.Thread(target=handler.run_sync, daemon=True)
    thread.start()
    logger.info("NLP Kafka consumer started")
    try:
        yield
    finally:
        pass


app = FastAPI(
    title="Voice Lens NLP Service",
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
    uvicorn.run("main:app", host="0.0.0.0", port=8004, reload=True)
