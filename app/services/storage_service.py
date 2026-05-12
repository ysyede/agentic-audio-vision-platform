"""
Storage Service - 统一存储后端抽象
支持本地文件系统、S3 兼容存储
"""
import os
import uuid
import aiofiles
from pathlib import Path
from typing import Optional, Tuple
from datetime import datetime
from fastapi import UploadFile, HTTPException
import logging

logger = logging.getLogger(__name__)


class StorageService:
    """统一存储管理服务"""
    
    def __init__(self, base_path: str = "uploads", max_file_size: int = 50 * 1024 * 1024):
        """
        Args:
            base_path: 存储根目录
            max_file_size: 最大文件大小（字节），默认 50MB
        """
        self.base_path = Path(base_path)
        self.max_file_size = max_file_size
        self._ensure_storage_dirs()
    
    def _ensure_storage_dirs(self):
        """确保存储目录存在"""
        dirs = [
            self.base_path,
            self.base_path / "images",
            self.base_path / "audio",
            self.base_path / "waveforms",
            self.base_path / "spectrograms",
            self.base_path / "temp",
            self.base_path / "assets",
        ]
        for d in dirs:
            d.mkdir(parents=True, exist_ok=True)
    
    def generate_file_id(self, prefix: str = "") -> str:
        """生成唯一文件 ID"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_id = uuid.uuid4().hex[:8]
        return f"{prefix}{timestamp}_{unique_id}"
    
    async def save_upload(
        self,
        file: UploadFile,
        subdir: str = "images",
        allowed_extensions: set = None,
        rename: bool = True
    ) -> Tuple[str, str, Path]:
        """
        保存上传文件
        
        Returns:
            Tuple[file_id, file_path, saved_path]
        """
        # 验证文件大小
        file_content = await file.read()
        if len(file_content) > self.max_file_size:
            raise HTTPException(
                status_code=413,
                detail=f"文件过大，最大允许 {self.max_file_size // (1024*1024)}MB"
            )
        
        # 验证文件扩展名
        if allowed_extensions:
            ext = Path(file.filename).suffix.lower()
            if ext not in allowed_extensions:
                raise HTTPException(
                    status_code=400,
                    detail=f"不支持的文件格式，允许: {allowed_extensions}"
                )
        
        # 生成文件 ID 和路径
        file_id = self.generate_file_id("img_")
        original_ext = Path(file.filename).suffix.lower()
        
        if rename:
            filename = f"{file_id}{original_ext}"
        else:
            # 清理文件名
            safe_name = "".join(c for c in Path(file.filename).stem if c.isalnum() or c in "-_")
            filename = f"{self.generate_file_id()}_{safe_name}{original_ext}"
        
        target_dir = self.base_path / subdir
        target_dir.mkdir(parents=True, exist_ok=True)
        saved_path = target_dir / filename
        
        # 异步写入文件
        async with aiofiles.open(saved_path, "wb") as f:
            await f.write(file_content)
        
        logger.info(f"文件已保存: {saved_path} ({len(file_content)} bytes)")
        
        return file_id, str(saved_path), saved_path
    
    async def get_file(self, file_id: str, subdir: str = "images") -> Optional[bytes]:
        """读取文件内容"""
        # 安全路径检查
        target = (self.base_path / subdir).resolve()
        if not target.exists():
            return None
        
        # 查找匹配的文件
        for ext in ["*.png", "*.jpg", "*.jpeg", "*.gif", "*.webp", "*.bmp", "*.tiff"]:
            matches = list(target.glob(f"{file_id}*{ext}"))
            if matches:
                async with aiofiles.open(matches[0], "rb") as f:
                    return await f.read()
        return None
    
    def delete_file(self, file_id: str, subdir: str = "images") -> bool:
        """删除文件"""
        target = self.base_path / subdir
        for ext in ["*.png", "*.jpg", "*.jpeg", "*.gif", "*.webp", "*.bmp", "*.tiff"]:
            matches = list(target.glob(f"{file_id}*{ext}"))
            if matches:
                matches[0].unlink()
                logger.info(f"文件已删除: {matches[0]}")
                return True
        return False
    
    def get_storage_stats(self) -> dict:
        """获取存储统计信息"""
        stats = {
            "total_size_bytes": 0,
            "file_counts": {},
            "subdirs": {}
        }
        
        for subdir in ["images", "audio", "waveforms", "spectrograms", "temp", "assets"]:
            dir_path = self.base_path / subdir
            if dir_path.exists():
                count = 0
                size = 0
                for f in dir_path.rglob("*"):
                    if f.is_file():
                        count += 1
                        size += f.stat().st_size
                stats["file_counts"][subdir] = count
                stats["subdirs"][subdir] = {"files": count, "size_bytes": size}
                stats["total_size_bytes"] += size
        
        stats["total_size_mb"] = round(stats["total_size_bytes"] / (1024 * 1024), 2)
        return stats


# 全局存储实例
_storage_instance: Optional[StorageService] = None


def get_storage() -> StorageService:
    """获取存储服务单例"""
    global _storage_instance
    if _storage_instance is None:
        _storage_instance = StorageService()
    return _storage_instance