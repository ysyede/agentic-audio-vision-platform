"""
Multimodal Agent API - 多模态智能代理端点
"""
import io
import json
import logging
from typing import Optional, Dict, Any
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse

from app.services import MultimodalAgent, ImageService, VisionService, AnalysisType
from app.api.deps import check_admin

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v3/agent", tags=["多模态代理"])


@router.post("/analyze")
async def multimodal_analyze(
    file: UploadFile = File(...),
    track_count: Optional[int] = Form(None),
    project_duration: Optional[float] = Form(None),
    audio_format: Optional[str] = Form(None),
    sample_rate: Optional[int] = Form(None),
    bit_depth: Optional[int] = Form(None),
    task: str = Form("audio_project_analysis")
):
    """
    多模态智能分析
    
    结合图像和音频上下文进行综合分析
    
    - **file**: 项目截图或波形图
    - **track_count**: 轨道数量
    - **project_duration**: 项目时长（秒）
    - **audio_format**: 音频格式
    - **sample_rate**: 采样率
    - **bit_depth**: 位深度
    - **task**: 分析任务类型
    """
    contents = await file.read()
    
    # 构建音频上下文
    audio_context = {}
    if track_count:
        audio_context["track_count"] = track_count
    if project_duration:
        audio_context["duration_seconds"] = project_duration
    if audio_format:
        audio_context["format"] = audio_format
    if sample_rate:
        audio_context["sample_rate"] = sample_rate
    if bit_depth:
        audio_context["bit_depth"] = bit_depth
    
    # 创建代理并执行分析
    agent = MultimodalAgent()
    
    try:
        result = agent.analyze_audio_project(contents, audio_context)
    except Exception as e:
        logger.error(f"多模态分析失败: {e}")
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")
    
    return JSONResponse({
        "success": True,
        "data": result.to_dict(),
        "task": task
    })


@router.post("/mixing-suggestions")
async def get_mixing_suggestions(
    file: UploadFile = File(...),
    track_count: Optional[int] = Form(None),
    genre: Optional[str] = Form(None),
    target_loudness: Optional[float] = Form(None)
):
    """
    获取混音改进建议
    
    - **file**: 混音器或项目截图
    - **track_count**: 轨道数量
    - **genre**: 音乐类型
    - **target_loudness**: 目标响度 (LUFS)
    """
    contents = await file.read()
    
    audio_context = {}
    if track_count:
        audio_context["track_count"] = track_count
    if genre:
        audio_context["genre"] = genre
    if target_loudness:
        audio_context["target_loudness_lufs"] = target_loudness
    
    agent = MultimodalAgent()
    result = agent.suggest_mixing_improvements(contents, audio_context)
    
    return JSONResponse({
        "success": True,
        "data": result.to_dict()
    })


@router.post("/classify-asset")
async def classify_audio_asset(
    file: UploadFile = File(...),
    asset_type: Optional[str] = Form(None),
    duration: Optional[float] = Form(None)
):
    """
    分类音频资产
    
    - **file**: 波形图或频谱图
    - **asset_type**: 资产类型提示
    - **duration**: 音频时长
    """
    contents = await file.read()
    
    audio_context = {}
    if asset_type:
        audio_context["suggested_type"] = asset_type
    if duration:
        audio_context["duration_seconds"] = duration
    
    agent = MultimodalAgent()
    result = agent.classify_audio_asset(contents, audio_context)
    
    return JSONResponse({
        "success": True,
        "data": result.to_dict()
    })


@router.post("/repair-suggestion")
async def suggest_audio_repair(
    file: UploadFile = File(...),
    issue_type: Optional[str] = Form(None),
    severity: Optional[str] = Form("medium")
):
    """
    音频修复建议
    
    - **file**: 波形图或频谱图
    - **issue_type**: 问题类型 (noise/clipping/dropout/hum)
    - **severity**: 严重程度 (low/medium/high)
    """
    contents = await file.read()
    
    audio_context = {}
    if issue_type:
        audio_context["issue_type"] = issue_type
    if severity:
        audio_context["severity"] = severity
    
    # 使用视觉分析检测问题
    image_service = ImageService()
    vision_service = VisionService()
    
    is_valid, msg, img = image_service.validate_image(contents)
    if not is_valid:
        raise HTTPException(status_code=400, detail=msg)
    
    # 分析图像
    result = vision_service.analyze(img, AnalysisType.WAVEFORM, audio_context)
    
    # 生成修复建议
    suggestions = []
    
    # 基于动态范围建议
    for element in result.elements:
        if element.type == "dynamic_range":
            dr = element.properties.get("value", 0)
            if dr > 180:
                suggestions.append({
                    "action": "apply_compression",
                    "description": "建议应用压缩以控制动态范围",
                    "parameters": {
                        "threshold_db": "-18",
                        "ratio": "4:1",
                        "attack_ms": "10",
                        "release_ms": "100"
                    },
                    "confidence": 0.8
                })
    
    # 基于问题类型建议
    if issue_type == "noise":
        suggestions.append({
            "action": "apply_noise_reduction",
            "description": "建议应用降噪处理",
            "parameters": {
                "reduction_db": "12",
                "sensitivity": "medium"
            },
            "confidence": 0.85
        })
    elif issue_type == "clipping":
        suggestions.append({
            "action": "apply_declipper",
            "description": "建议应用削波修复",
            "parameters": {
                "threshold_db": "-1",
                "method": "interpolation"
            },
            "confidence": 0.9
        })
    elif issue_type == "hum":
        suggestions.append({
            "action": "apply_notch_filter",
            "description": "建议应用陷波滤波器去除交流声",
            "parameters": {
                "frequency_hz": "50",
                "q_factor": "35",
                "harmonics": [100, 150, 200]
            },
            "confidence": 0.9
        })
    
    return JSONResponse({
        "success": True,
        "data": {
            "vision_analysis": result.to_dict(),
            "repair_suggestions": suggestions,
            "issue_type": issue_type,
            "severity": severity
        }
    })


@router.get("/capabilities")
async def get_agent_capabilities():
    """获取多模态代理的能力列表"""
    return JSONResponse({
        "success": True,
        "data": {
            "tasks": [
                {
                    "id": "audio_project_analysis",
                    "name": "音频项目分析",
                    "description": "分析 DAW 项目截图，检测轨道布局、插件状态等",
                    "inputs": ["image"],
                    "outputs": ["track_count", "layout_analysis", "suggestions"]
                },
                {
                    "id": "mixing_assist",
                    "name": "混音辅助",
                    "description": "基于视觉分析提供混音改进建议",
                    "inputs": ["image", "track_count", "genre"],
                    "outputs": ["grouping_suggestions", "routing_suggestions"]
                },
                {
                    "id": "audio_repair_suggestion",
                    "name": "音频修复建议",
                    "description": "基于波形/频谱分析提供修复建议",
                    "inputs": ["image", "issue_type"],
                    "outputs": ["repair_actions", "parameters"]
                },
                {
                    "id": "asset_classification",
                    "name": "资产分类",
                    "description": "自动分类音频资产类型",
                    "inputs": ["image", "duration"],
                    "outputs": ["category", "subgenre", "tags"]
                },
                {
                    "id": "workflow_optimization",
                    "name": "工作流优化",
                    "description": "优化项目组织和工作流",
                    "inputs": ["image", "track_count"],
                    "outputs": ["organization_suggestions", "efficiency_tips"]
                },
                {
                    "id": "quality_assurance",
                    "name": "质量检查",
                    "description": "音频质量检查和评估",
                    "inputs": ["image"],
                    "outputs": ["quality_score", "issues", "recommendations"]
                }
            ],
            "supported_image_types": [
                "DAW project screenshot",
                "Waveform visualization",
                "Spectrogram visualization",
                "Mixer view"
            ],
            "version": "3.0.0"
        }
    })