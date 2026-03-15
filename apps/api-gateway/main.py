import time
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from redis.asyncio import Redis

from config import get_settings
from database import close_db, init_db
import dependencies
from middleware.correlation_id import CorrelationIdMiddleware
from middleware.rate_limiter import RateLimitMiddleware
from routers import auth_router, proxy_router, sessions_router

START_TIME = time.time()


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    await init_db(settings.DATABASE_URL)
    redis = Redis.from_url(settings.REDIS_URL, decode_responses=True)
    dependencies.redis_client = redis
    app.state.redis = redis
    try:
        yield
    finally:
        await close_db()
        await redis.aclose()
        dependencies.redis_client = None


app = FastAPI(
    title="Voice Lens API Gateway",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(RateLimitMiddleware, redis_client=None)
app.add_middleware(CorrelationIdMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth_router.router, prefix="/auth", tags=["auth"])
app.include_router(sessions_router.router, prefix="/api/sessions", tags=["sessions"])
app.include_router(proxy_router.router, prefix="/api", tags=["proxy"])


@app.get("/health")
async def health() -> dict:
    return {
        "status": "healthy",
        "version": "1.0.0",
        "uptime_seconds": round(time.time() - START_TIME, 2),
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
