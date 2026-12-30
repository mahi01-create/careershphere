from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles

from database import Base, engine
import models  # noqa: F401 - ensures all ORM tables are registered before create_all
from routes import router

app = FastAPI(title="Career Sphere API")

app.add_middleware(GZipMiddleware, minimum_size=500)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_cache_headers(request: Request, call_next):
    response = await call_next(request)
    path = request.url.path.lower()
    if path.endswith((".css", ".js")):
        response.headers.setdefault("Cache-Control", "public, max-age=3600")
    elif path.endswith(".html") or path == "/":
        response.headers.setdefault("Cache-Control", "no-cache")
    return response


@app.get("/health")
def health_check():
    return {"status": "ok"}


# Create database tables
Base.metadata.create_all(bind=engine)

# Include API routes
app.include_router(router)

# Serve frontend files
FRONTEND_DIR = BASE_DIR.parent / "frontend"
app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
