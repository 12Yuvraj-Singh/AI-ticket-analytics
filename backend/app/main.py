import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from .routes.api import router as api_router
from .services.rag_service import RAGService
from .middleware.audit import AuditLogMiddleware

app = FastAPI(title="IT Ticket Auto-Resolution Platform API", version="2.0.0")

# Enable CORS for local integrations
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add JSON structured audit logging middleware
app.add_middleware(AuditLogMiddleware, log_dir="logs")

# Seed Knowledge Base on startup
@app.on_event("startup")
def startup_event():
    RAGService.seed_kb_if_empty()

# Include REST API endpoints
app.include_router(api_router, prefix="/api")

# Serve Web Frontend assets
frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frontend"))
if os.path.exists(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")

@app.get("/")
def read_root():
    index_path = os.path.join(frontend_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"status": "API active", "docs": "/docs"}
