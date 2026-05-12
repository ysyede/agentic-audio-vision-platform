"""
🎨 AGENTIC AUDIO VISION PLATFORM v3.0 - Multi-Modal AI Audio Vision Understanding
-----------------------------------------------------------------------------------
This service provides the visual intelligence layer for the
REAPER-Pro AI ecosystem, enabling AI-powered audio production
through visual understanding of DAW interfaces, waveforms, and spectrograms.

Core Capabilities:
- Vision Core: Audio project screenshot analysis, waveform/spectrogram processing
- Multimodal Agent: AI-powered mixing assistance, asset classification, repair suggestions
- Media Pipeline: Image processing, visualization generation, storage management
- Zero-Trust Security: Hardware-locked licensing with RSA-256 encryption

Design Patterns:
- Service Layer Architecture (ImageService, VisionService, MultimodalAgent)
- Storage Abstraction (Local/S3-compatible)
- Async I/O for High-Throughput Vision Processing

© 2026 REAPER-Pro AI Labs. All rights reserved.
"""

from fastapi import FastAPI, Depends, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, StreamingResponse
import os
import logging
import time
import io
from .api import auth, admin, update
from .api import image, vision, multimodal
from .db.session import init_db
from .core.config import ROOT_DIR
from .services import get_storage

from contextlib import asynccontextmanager

# ===================== System Logging (Industrial Grade) =====================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s (%(process)d) — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("NexusGateway")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize high-performance database session
    logger.info("Initializing Nexus Security Database Engine...")
    init_db()
    logger.info("Database initialized. Ready for Agentic validation.")
    
    # Initialize storage service
    logger.info("Initializing Multi-Modal Storage Engine...")
    storage = get_storage()
    stats = storage.get_storage_stats()
    logger.info(f"Storage initialized: {stats['total_size_mb']}MB used across {sum(stats['file_counts'].values())} files")
    
    yield
    logger.info("Agentic Audio Vision Platform v3.0 shutting down...")

app = FastAPI(
    title="Agentic Audio Vision Platform v3.0",
    description="""
    **Agentic Audio Vision Platform v3.0** is the industrial-grade visual intelligence 
    platform for the REAPER-Pro AI ecosystem.
    
    ## Core Features
    
    ### 🎨 Multi-Modal Vision
    - **Audio Project Analysis**: Detect track layout, mixer regions, plugin windows from DAW screenshots
    - **Waveform Processing**: Generate and analyze waveform visualizations
    - **Spectrogram Analysis**: Frequency-time analysis for audio content understanding
    - **Color Analysis**: UI theme detection, color palette extraction
    
    ### 🤖 Multimodal AI Agent
    - **Mixing Assistance**: Intelligent suggestions for track grouping, bus routing
    - **Asset Classification**: Auto-categorize audio assets from waveform/spectrogram
    - **Repair Suggestions**: Detect and suggest fixes for noise, clipping, hum
    - **Workflow Optimization**: Organize large projects efficiently
    
    ### 📦 Media Pipeline
    - Image upload, processing, and storage management
    - Waveform and spectrogram generation
    - Multi-format support (PNG, JPG, WebP, etc.)
    
    ### 🔐 Identity & Security (Integrated)
    - Hardware-locked licensing with RSA-256 encryption
    - Zero-trust validation for all requests
    
    ## API Versions
    - `/api/v2/*` - Identity, Licensing, Asset Delivery
    - `/api/v3/*` - Vision, Multimodal Agent, Media Pipeline
    """,
    version="3.0.0-vision",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# ===================== Middleware: Agent Telemetry & Audit =====================
@app.middleware("http")
async def audit_agent_activity(request: Request, call_next):
    """
    Middleware to monitor and audit AI Agent requests for security and
    token consumption analysis.
    """
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time

    # Log high-signal telemetry for AI auditing
    logger.info(
        f"Agent_Req: {request.method} {request.url.path} | "
        f"Status: {response.status_code} | Latency: {process_time:.4f}s"
    )
    return response

# ===================== System Routes & Health Check =====================
@app.get("/health", tags=["System"])
def health_check():
    return {
        "status": "active",
        "service": "Nexus Gateway",
        "uptime_node": os.uname().nodename if hasattr(os, 'uname') else "win-host",
        "version": "2.1.0"
    }

# Mount static assets for the Admin Dashboard
STATIC_DIR = os.path.join(ROOT_DIR, "static")
os.makedirs(STATIC_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# ===================== Admin & UI Routes =====================
@app.get("/admin", include_in_schema=False)
def admin_page():
    return FileResponse(os.path.join(ROOT_DIR, "admin.html"),
                        headers={"Cache-Control": "no-cache, no-store, must-revalidate"})

@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    fav = os.path.join(ROOT_DIR, "static", "favicon.ico")
    return FileResponse(fav) if os.path.exists(fav) else None

# ===================== API Route Integration =====================
# Integrated with a modular approach to support horizontal scaling

# v2: Legacy Identity & Security APIs
app.include_router(auth.router, prefix="/api/v2/auth", tags=["v2 - Identity"])
app.include_router(admin.router, prefix="/api/v2/admin", tags=["v2 - Governance"])
app.include_router(update.router, prefix="/api/v2/update", tags=["v2 - Asset Delivery"])

# v3: Multi-Modal Vision & AI Agent APIs (NEW)
app.include_router(image.router, prefix="/api/v3/image", tags=["v3 - Image Management"])
app.include_router(vision.router, prefix="/api/v3/vision", tags=["v3 - Vision Analysis"])
app.include_router(multimodal.router, prefix="/api/v3/agent", tags=["v3 - Multimodal Agent"])

# ===================== Storage & Media Routes =====================
@app.get("/media/storage/stats", tags=["Media"])
async def get_media_storage_stats():
    """获取媒体存储统计信息"""
    storage = get_storage()
    return {
        "success": True,
        "data": storage.get_storage_stats()
    }

@app.get("/media/preview/{file_id}", tags=["Media"])
async def get_media_preview(
    file_id: str,
    subdir: str = "images",
    max_width: int = 800,
    max_height: int = 600
):
    """获取媒体文件预览"""
    from PIL import Image
    storage = get_storage()
    file_data = await storage.get_file(file_id, subdir)
    
    if not file_data:
        return {"success": False, "error": "File not found"}
    
    img = Image.open(io.BytesIO(file_data))
    
    if img.width > max_width or img.height > max_height:
        ratio = min(max_width / img.width, max_height / img.height)
        new_size = (int(img.width * ratio), int(img.height * ratio))
        img = img.resize(new_size, Image.LANCZOS)
        
        buffer = io.BytesIO()
        img.save(buffer, format="PNG", optimize=True)
        buffer.seek(0)
        file_data = buffer.getvalue()
    
    return StreamingResponse(
        io.BytesIO(file_data),
        media_type="image/png"
    )

logger.info("Agentic Audio Vision Platform v3.0 initialized successfully.")
logger.info("Vision Core: Active | Multimodal Agent: Active | Media Pipeline: Active")
