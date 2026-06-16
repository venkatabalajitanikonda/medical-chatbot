import os
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager

from app.database import engine, Base, AsyncSessionLocal
# Import models to ensure they register on Base.metadata
import app.models
from app.routers import auth, chat, doc, admin, prescription
from app.routers.auth import seed_admin
from app.config import settings

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize database tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Seed default system admin account
    async with AsyncSessionLocal() as session:
        try:
            await seed_admin(session)
        except Exception as e:
            print(f"Main Lifespan: Failed to seed admin user ({e})")
            
    yield

app = FastAPI(
    title="MedGPT AI API",
    description="ChatGPT-like Conversational AI Assistant with Advanced Medical Intelligence",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for frontend interface
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register endpoints under '/api' prefix
app.include_router(auth.router, prefix="/api")
app.include_router(chat.router, prefix="/api")
app.include_router(doc.router, prefix="/api")
app.include_router(admin.router, prefix="/api")
app.include_router(prescription.router, prefix="/api")

# Mount frontend static assets folder if it exists
frontend_assets_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "dist", "assets"))
if os.path.exists(frontend_assets_path):
    app.mount("/assets", StaticFiles(directory=frontend_assets_path), name="assets")

@app.get("/")
async def root(request: Request):
    # If the browser requests HTML (e.g. user visiting the page)
    accept = request.headers.get("accept", "")
    if "text/html" in accept:
        frontend_dist_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "dist"))
        index_path = os.path.join(frontend_dist_path, "index.html")
        if os.path.exists(index_path):
            return FileResponse(index_path)
            
    # Otherwise return the JSON status (for API health checks)
    has_gemini = settings.GEMINI_API_KEY and settings.GEMINI_API_KEY != "your_gemini_api_key_here" and settings.GEMINI_API_KEY != ""
    return {
        "status": "online",
        "app": "MedGPT AI API",
        "version": "1.0.0",
        "llm_connected": bool(has_gemini)
    }

