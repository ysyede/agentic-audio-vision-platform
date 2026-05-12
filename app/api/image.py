"""
Image API - 图像上传与处理端点
"""
import io
import base64
import logging
from typing import Optional
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends, BackgroundTasks
from fastapi.responses import JSONResponse, StreamingResponse
from PIL import Image

from app.services import ImageService, StorageService, get_storage
from app.api.deps import check_admin

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v3/image", tags=["图像管理"])


@router.post("/upload")
async def upload_image(
    file: UploadFile = File(...),
    subdir: str = Form("images"),
    generate_waveform: bool = Form(False),
    metadata: Optional[str] = Form(None)
):
    """
    上传图像文件
    
    - **file**: 图像文件
    - **subdir**: 存储子目录 (images/audio/waveforms/spectrograms)
    - **generate_waveform**: 是否生成波形预览
    - **metadata**: JSON 格式的元数据
    """
    # 验证文件类型
    allowed_extensions = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".tiff"}
    ext = "." + file.filename.split(".")[-1].lower() if "." in file.filename else ""
    
    if ext not in allowed_extensions:
        raise HTTPException(status_code=400, detail=f"不支持的文件格式: {ext}")
    
    # 读取文件内容
    contents = await file.read()
    
    # 验证图像
    image_service = ImageService()
    is_valid, msg, img = image_service.validate_image(contents)
    
    if not is_valid:
        raise HTTPException(status_code=400, detail=msg)
    
    # 保存文件
    storage = get_storage()
    file_id, file_path, saved_path = await storage.save_upload(
        file, subdir=subdir, allowed_extensions=allowed_extensions
    )
    
    # 生成元数据
    response_data = {
        "file_id": file_id,
        "file_path": file_path,
        "original_filename": file.filename,
        "size_bytes": len(contents),
        "dimensions": {"width": img.width, "height": img.height},
        "format": img.format,
        "mode": img.mode,
        "uploaded_at": str(saved_path.stat().st_mtime) if saved_path.exists() else None
    }
    
    # 解析并附加用户元数据
    if metadata:
        import json
        try:
            response_data["user_metadata"] = json.loads(metadata)
        except json.JSONDecodeError:
            response_data["user_metadata"] = {"raw": metadata}
    
    # 生成波形预览（如果请求）
    if generate_waveform:
        # 创建占位波形（实际应用中会从音频生成）
        waveform_data = image_service.create_waveform_visualization(
            audio_data=[0.5, 0.8, 0.3, 0.9, 0.2, 0.7, 0.4, 0.6, 0.1, 0.8] * 80,
            width=img.width,
            height=200,
            color_scheme="default"
        )
        
        # 保存波形图
        waveform_id, waveform_path, _ = await storage.save_upload(
            UploadFile(filename=f"{file_id}_waveform.png", file=io.BytesIO(waveform_data)),
            subdir="waveforms"
        )
        response_data["waveform_preview"] = {
            "file_id": waveform_id,
            "file_path": waveform_path
        }
    
    return JSONResponse({
        "success": True,
        "data": response_data,
        "message": "图像上传成功"
    })


@router.post("/process")
async def process_image(
    file: UploadFile = File(...),
    operation: str = Form("resize"),
    width: Optional[int] = Form(None),
    height: Optional[int] = Form(None),
    format: str = Form("PNG"),
    quality: int = Form(95)
):
    """
    处理图像
    
    - **operation**: 操作类型 (resize/crop/convert/analyze)
    - **width**: 目标宽度
    - **height**: 目标高度
    - **format**: 输出格式
    - **quality**: 质量 (1-100)
    """
    image_service = ImageService()
    
    # 读取文件
    contents = await file.read()
    is_valid, msg, img = image_service.validate_image(contents)
    
    if not is_valid:
        raise HTTPException(status_code=400, detail=msg)
    
    # 执行操作
    if operation == "resize":
        if not width or not height:
            raise HTTPException(status_code=400, detail="resize 需要 width 和 height")
        
        processed, metadata = image_service.preprocess(
            img,
            target_size=(width, height),
            format=format,
            quality=quality
        )
        
        return StreamingResponse(
            io.BytesIO(processed),
            media_type=f"image/{format.lower()}",
            headers={"X-Processing-Metadata": str(metadata)}
        )
    
    elif operation == "convert":
        processed, metadata = image_service.preprocess(
            img,
            format=format,
            quality=quality
        )
        
        return StreamingResponse(
            io.BytesIO(processed),
            media_type=f"image/{format.lower()}",
            headers={"X-Processing-Metadata": str(metadata)}
        )
    
    elif operation == "analyze":
        from app.services import VisionService, AnalysisType
        
        vision_service = VisionService()
        result = vision_service.analyze(img, AnalysisType.GENERAL)
        
        return JSONResponse({
            "success": True,
            "data": result.to_dict()
        })
    
    else:
        raise HTTPException(status_code=400, detail=f"不支持的操作: {operation}")


@router.get("/storage/stats")
async def get_storage_stats():
    """获取存储统计信息"""
    storage = get_storage()
    return JSONResponse({
        "success": True,
        "data": storage.get_storage_stats()
    })


@router.delete("/delete")
async def delete_image(
    file_id: str = Form(...),
    subdir: str = Form("images"),
    admin: bool = Depends(check_admin)
):
    """删除图像文件（需要管理员权限）"""
    storage = get_storage()
    success = storage.delete_file(file_id, subdir)
    
    return JSONResponse({
        "success": success,
        "message": "文件已删除" if success else "文件未找到"
    })


@router.get("/preview/{file_id}")
async def get_image_preview(
    file_id: str,
    subdir: str = "images",
    max_width: int = 800,
    max_height: int = 600
):
    """获取图像预览"""
    storage = get_storage()
    image_data = await storage.get_file(file_id, subdir)
    
    if not image_data:
        raise HTTPException(status_code=404, detail="文件未找到")
    
    # 调整尺寸
    img = Image.open(io.BytesIO(image_data))
    
    if img.width > max_width or img.height > max_height:
        ratio = min(max_width / img.width, max_height / img.height)
        new_size = (int(img.width * ratio), int(img.height * ratio))
        img = img.resize(new_size, Image.LANCZOS)
        
        buffer = io.BytesIO()
        img.save(buffer, format="PNG", optimize=True)
        buffer.seek(0)
        image_data = buffer.getvalue()
    
    return StreamingResponse(
        io.BytesIO(image_data),
        media_type="image/png"
    )