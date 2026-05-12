"""
Vision API - 视觉分析端点
"""
import io
import json
import logging
from typing import Optional, Dict, Any
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from fastapi.responses import JSONResponse
from PIL import Image

from app.services import VisionService, ImageService, AnalysisType
from app.api.deps import check_admin

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v3/vision", tags=["视觉分析"])


@router.post("/analyze")
async def analyze_image(
    file: UploadFile = File(...),
    analysis_type: str = Form("general"),
    context: Optional[str] = Form(None)
):
    """
    通用图像分析
    
    - **file**: 图像文件
    - **analysis_type**: 分析类型 (general/audio_project/waveform/spectrogram/color_analysis)
    - **context**: JSON 格式的上下文信息
    """
    # 读取文件
    contents = await file.read()
    
    image_service = ImageService()
    is_valid, msg, img = image_service.validate_image(contents)
    
    if not is_valid:
        raise HTTPException(status_code=400, detail=msg)
    
    # 解析分析类型
    try:
        analysis = AnalysisType(analysis_type)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"不支持的分析类型: {analysis_type}")
    
    # 解析上下文
    context_data = {}
    if context:
        try:
            context_data = json.loads(context)
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="无效的上下文 JSON")
    
    # 执行分析
    vision_service = VisionService()
    result = vision_service.analyze(img, analysis, context_data)
    
    return JSONResponse({
        "success": True,
        "data": result.to_dict()
    })


@router.post("/audio-project")
async def analyze_audio_project(
    file: UploadFile = File(...),
    track_count: Optional[int] = Form(None),
    project_duration: Optional[float] = Form(None),
    reaper_version: Optional[str] = Form(None)
):
    """
    分析音频项目截图（DAW 界面）
    
    检测轨道数量、布局、混音器区域、插件窗口等
    """
    contents = await file.read()
    
    image_service = ImageService()
    is_valid, msg, img = image_service.validate_image(contents)
    
    if not is_valid:
        raise HTTPException(status_code=400, detail=msg)
    
    # 构建上下文
    context = {}
    if track_count:
        context["provided_track_count"] = track_count
    if project_duration:
        context["duration_seconds"] = project_duration
    if reaper_version:
        context["daw"] = "REAPER"
        context["daw_version"] = reaper_version
    
    # 执行分析
    vision_service = VisionService()
    result = vision_service.analyze(img, AnalysisType.AUDIO_PROJECT, context)
    
    return JSONResponse({
        "success": True,
        "data": result.to_dict()
    })


@router.post("/waveform")
async def analyze_waveform(
    file: UploadFile = File(...),
    audio_duration: Optional[float] = Form(None),
    sample_rate: Optional[int] = Form(None)
):
    """
    分析波形图
    
    检测峰值区域、动态范围、节奏特征等
    """
    contents = await file.read()
    
    image_service = ImageService()
    is_valid, msg, img = image_service.validate_image(contents)
    
    if not is_valid:
        raise HTTPException(status_code=400, detail=msg)
    
    context = {}
    if audio_duration:
        context["duration_seconds"] = audio_duration
    if sample_rate:
        context["sample_rate"] = sample_rate
    
    vision_service = VisionService()
    result = vision_service.analyze(img, AnalysisType.WAVEFORM, context)
    
    return JSONResponse({
        "success": True,
        "data": result.to_dict()
    })


@router.post("/spectrogram")
async def analyze_spectrogram(
    file: UploadFile = File(...),
    frequency_range: Optional[str] = Form(None),
    audio_duration: Optional[float] = Form(None)
):
    """
    分析频谱图
    
    检测频率分布、音高变化、频谱特征等
    """
    contents = await file.read()
    
    image_service = ImageService()
    is_valid, msg, img = image_service.validate_image(contents)
    
    if not is_valid:
        raise HTTPException(status_code=400, detail=msg)
    
    context = {}
    if frequency_range:
        context["frequency_range"] = frequency_range
    if audio_duration:
        context["duration_seconds"] = audio_duration
    
    vision_service = VisionService()
    result = vision_service.analyze(img, AnalysisType.SPECTROGRAM, context)
    
    return JSONResponse({
        "success": True,
        "data": result.to_dict()
    })


@router.post("/waveform/generate")
async def generate_waveform_visualization(
    audio_data: str = Form(...),  # JSON 数组
    width: int = Form(800),
    height: int = Form(200),
    color_scheme: str = Form("default"),
    show_grid: bool = Form(True)
):
    """
    生成波形可视化图像
    
    - **audio_data**: JSON 格式的音频采样数据数组
    - **width**: 图像宽度
    - **height**: 图像高度
    - **color_scheme**: 颜色方案 (default/professional/retro/neon)
    """
    try:
        data = json.loads(audio_data)
        if not isinstance(data, list):
            raise ValueError("audio_data 必须是数组")
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="无效的音频数据 JSON")
    
    image_service = ImageService()
    waveform_bytes = image_service.create_waveform_visualization(
        audio_data=data,
        width=width,
        height=height,
        color_scheme=color_scheme,
        show_grid=show_grid
    )
    
    return StreamingResponse(
        io.BytesIO(waveform_bytes),
        media_type="image/png",
        headers={"X-Generated": "waveform"}
    )


@router.post("/spectrogram/generate")
async def generate_spectrogram_visualization(
    frequency_data: str = Form(...),  # JSON 二维数组
    width: int = Form(800),
    height: int = Form(400)
):
    """
    生成频谱图可视化图像
    
    - **frequency_data**: JSON 格式的二维数组 [time_frames][frequency_bins]
    """
    try:
        data = json.loads(frequency_data)
        if not isinstance(data, list) or not isinstance(data[0], list):
            raise ValueError("frequency_data 必须是二维数组")
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="无效的频谱数据 JSON")
    
    image_service = ImageService()
    spectrogram_bytes = image_service.create_spectrogram_visualization(
        frequency_data=data,
        width=width,
        height=height
    )
    
    return StreamingResponse(
        io.BytesIO(spectrogram_bytes),
        media_type="image/png",
        headers={"X-Generated": "spectrogram"}
    )


@router.get("/color-schemes")
async def get_color_schemes():
    """获取可用的波形颜色方案"""
    return JSONResponse({
        "success": True,
        "data": {
            "default": {"waveform": "#4F46E5", "background": "#0F172A"},
            "professional": {"waveform": "#10B981", "background": "#1E293B"},
            "retro": {"waveform": "#F59E0B", "background": "#1C1917"},
            "neon": {"waveform": "#EC4899", "background": "#0C0A09"}
        }
    })