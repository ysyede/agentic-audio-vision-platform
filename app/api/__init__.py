"""
Nexus Gateway v3.0 - API Routes
"""
from .auth import router as auth_router
from .admin import router as admin_router
from .update import router as update_router
from .image import router as image_router
from .vision import router as vision_router
from .multimodal import router as multimodal_router

__all__ = [
    "auth_router",
    "admin_router",
    "update_router",
    "image_router",
    "vision_router",
    "multimodal_router",
]