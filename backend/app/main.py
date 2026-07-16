import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from app.routers import auth, chat
from app.services.groq_service import groq_service
from app.services.scheduler import scheduler

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup actions
    scheduler.start()
    yield
    # Shutdown actions
    scheduler.stop()

app = FastAPI(
    title="AI-Powered Power BI Dashboard Generator API",
    description="Backend AI Orchestrator & Identity management system",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS for local development and future production frontend domain
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict this to frontend host in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers
app.include_router(auth.router)
app.include_router(chat.router)


# Serve Frontend static assets
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")


@app.get("/")
def read_root():
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {
        "status": "online",
        "service": "AI Power BI Dashboard Generator API (Frontend files not found)",
        "version": "1.0.0"
    }

@app.get("/app.js")
def read_js():
    js_path = os.path.join(FRONTEND_DIR, "app.js")
    if os.path.exists(js_path):
        return FileResponse(js_path)
    return {"error": "JavaScript asset not found"}

@app.get("/api/health")
def health_check():
    """
    Health check endpoint that verifies Groq API connection.
    """
    groq_ok = False
    try:
        groq_ok = groq_service.test_connection()
    except Exception:
        pass
        
    return {
        "status": "healthy" if groq_ok else "degraded",
        "integrations": {
            "groq_api": "connected" if groq_ok else "disconnected"
        }
    }

