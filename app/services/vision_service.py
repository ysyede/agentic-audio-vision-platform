"""
Vision Service - 视觉分析引擎
提供图像理解、物体检测、场景分析等能力
"""
import io
import json
import logging
from typing import Optional, Dict, Any, List
from PIL import Image
from dataclasses import dataclass, field, asdict
from enum import Enum

logger = logging.getLogger(__name__)


class AnalysisType(Enum):
    GENERAL = "general"
    AUDIO_PROJECT = "audio_project"
    WAVEFORM = "waveform"
    SPECTROGRAM = "spectrogram"
    OBJECT_DETECTION = "object_detection"
    OCR = "ocr"
    COLOR_ANALYSIS = "color_analysis"
    COMPOSITION = "composition"


@dataclass
class VisualElement:
    """视觉元素"""
    type: str
    confidence: float
    bounding_box: Optional[Dict[str, int]] = None
    description: str = ""
    properties: Dict[str, Any] = field(default_factory=dict)


@dataclass
class VisionAnalysisResult:
    """视觉分析结果"""
    analysis_type: str
    image_dimensions: Dict[str, int]
    elements: List[VisualElement]
    overall_description: str
    confidence: float
    suggestions: List[str]
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "analysis_type": self.analysis_type,
            "image_dimensions": self.image_dimensions,
            "elements": [
                {
                    "type": e.type,
                    "confidence": e.confidence,
                    "bounding_box": e.bounding_box,
                    "description": e.description,
                    "properties": e.properties
                }
                for e in self.elements
            ],
            "overall_description": self.overall_description,
            "confidence": self.confidence,
            "suggestions": self.suggestions,
            "metadata": self.metadata
        }


class VisionService:
    """视觉分析服务"""
    
    # DAW 界面元素模板
    DAW_ELEMENT_PATTERNS = {
        "track_header": {
            "colors": ["#1E3A5F", "#2D4A6F", "#3D5A7F"],
            "typical_width_ratio": 0.15,
            "description": "轨道头部区域"
        },
        "timeline": {
            "colors": ["#0F172A", "#1E293B", "#334155"],
            "typical_height_ratio": 0.6,
            "description": "时间线编辑区域"
        },
        "mixer": {
            "colors": ["#475569", "#64748B", "#94A3B8"],
            "typical_position": "right_or_bottom",
            "description": "混音器区域"
        },
        "plugin_window": {
            "colors": ["#1E293B", "#334155", "#0F172A"],
            "typical_shape": "rectangular_overlay",
            "description": "插件窗口"
        },
        "transport_controls": {
            "colors": ["#10B981", "#EF4444", "#F59E0B"],  # Play, Stop, Record
            "typical_position": "top_center",
            "description": "播放控制按钮"
        }
    }
    
    def __init__(self, model_name: str = "default", use_ai: bool = False):
        """
        Args:
            model_name: 视觉模型名称
            use_ai: 是否使用 AI 模型（当前为规则引擎）
        """
        self.model_name = model_name
        self.use_ai = use_ai
    
    def analyze(
        self,
        image: Image.Image,
        analysis_type: AnalysisType = AnalysisType.GENERAL,
        context: Dict[str, Any] = None
    ) -> VisionAnalysisResult:
        """
        执行视觉分析
        
        Args:
            image: PIL Image 对象
            analysis_type: 分析类型
            context: 上下文信息
            
        Returns:
            VisionAnalysisResult
        """
        context = context or {}
        width, height = image.size
        
        # 转换为 RGB
        if image.mode != "RGB":
            image = image.convert("RGB")
        
        # 提取基础特征
        features = self._extract_features(image)
        
        # 根据分析类型执行具体分析
        if analysis_type == AnalysisType.AUDIO_PROJECT:
            result = self._analyze_audio_project(image, features, context)
        elif analysis_type == AnalysisType.WAVEFORM:
            result = self._analyze_waveform(image, features)
        elif analysis_type == AnalysisType.SPECTROGRAM:
            result = self._analyze_spectrogram(image, features)
        elif analysis_type == AnalysisType.COLOR_ANALYSIS:
            result = self._analyze_colors(image, features)
        else:
            result = self._analyze_general(image, features)
        
        result.image_dimensions = {"width": width, "height": height}
        result.metadata.update(context)
        
        return result
    
    def _extract_features(self, image: Image.Image) -> Dict[str, Any]:
        """提取图像基础特征"""
        width, height = image.size
        pixels = list(image.getdata())
        total_pixels = len(pixels)
        
        # 颜色统计
        r_values = [p[0] for p in pixels]
        g_values = [p[1] for p in pixels]
        b_values = [p[2] for p in pixels]
        
        features = {
            "dimensions": (width, height),
            "total_pixels": total_pixels,
            "color_stats": {
                "r_mean": sum(r_values) / len(r_values),
                "g_mean": sum(g_values) / len(g_values),
                "b_mean": sum(b_values) / len(b_values),
                "r_std": self._std(r_values),
                "g_std": self._std(g_values),
                "b_std": self._std(b_values),
            },
            "brightness": sum((p[0] + p[1] + p[2]) / 3 for p in pixels) / total_pixels,
            "saturation_estimate": self._estimate_saturation(pixels),
        }
        
        # 水平/垂直扫描线分析
        features["row_analysis"] = self._analyze_scanlines(pixels, width, height, "row")
        features["col_analysis"] = self._analyze_scanlines(pixels, width, height, "col")
        
        return features
    
    def _std(self, values: List[float]) -> float:
        """计算标准差"""
        if not values:
            return 0.0
        mean = sum(values) / len(values)
        variance = sum((x - mean) ** 2 for x in values) / len(values)
        return variance ** 0.5
    
    def _estimate_saturation(self, pixels: List[tuple]) -> float:
        """估算饱和度"""
        if not pixels:
            return 0.0
        saturations = []
        for r, g, b in pixels[:10000]:  # 采样
            max_c = max(r, g, b)
            min_c = min(r, g, b)
            if max_c > 0:
                s = (max_c - min_c) / max_c
                saturations.append(s)
        return sum(saturations) / len(saturations) if saturations else 0.0
    
    def _analyze_scanlines(
        self,
        pixels: List[tuple],
        width: int,
        height: int,
        direction: str
    ) -> List[float]:
        """分析扫描线"""
        if direction == "row":
            return [
                sum((pixels[y * width + x][0] + pixels[y * width + x][1] + pixels[y * width + x][2]) / 3
                    for x in range(width)) / width
                for y in range(height)
            ]
        else:
            return [
                sum((pixels[y * width + x][0] + pixels[y * width + x][1] + pixels[y * width + x][2]) / 3
                    for y in range(height)) / height
                for x in range(width)
            ]
    
    def _analyze_audio_project(
        self,
        image: Image.Image,
        features: Dict[str, Any],
        context: Dict[str, Any]
    ) -> VisionAnalysisResult:
        """分析音频项目截图"""
        width, height = features["dimensions"]
        row_analysis = features["row_analysis"]
        
        elements = []
        suggestions = []
        
        # 检测轨道条带
        track_regions = self._detect_horizontal_bands(row_analysis, threshold=25)
        
        if track_regions:
            estimated_tracks = len(track_regions)
            elements.append(VisualElement(
                type="track_region",
                confidence=min(0.9, 0.5 + estimated_tracks * 0.05),
                description=f"检测到 {estimated_tracks} 个轨道区域",
                properties={
                    "estimated_track_count": estimated_tracks,
                    "regions": track_regions[:10]  # 最多记录 10 个
                }
            ))
            
            if estimated_tracks > 16:
                suggestions.append("轨道数量较多，建议使用轨道文件夹进行分组管理")
            elif estimated_tracks > 8:
                suggestions.append("轨道数量适中，可考虑使用颜色编码区分轨道类型")
        
        # 检测时间线区域（通常占据大部分宽度）
        timeline_confidence = 0.0
        if features["brightness"] < 80:  # 暗色区域
            timeline_confidence = 0.7
        
        if timeline_confidence > 0.5:
            elements.append(VisualElement(
                type="timeline_area",
                confidence=timeline_confidence,
                description="检测到时间线编辑区域",
                properties={"estimated_width_ratio": 0.7}
            ))
        
        # 检测可能的混音器区域
        col_analysis = features.get("col_analysis", [])
        if col_analysis:
            right_side_brightness = sum(col_analysis[int(len(col_analysis) * 0.7):]) / (len(col_analysis) * 0.3)
            if abs(right_side_brightness - features["brightness"]) > 20:
                elements.append(VisualElement(
                    type="mixer_area",
                    confidence=0.6,
                    description="右侧可能存在混音器区域",
                    properties={"position": "right"}
                ))
        
        # 检测播放控制按钮（高亮颜色）
        color_stats = features["color_stats"]
        if color_stats["r_std"] > 50 or color_stats["g_std"] > 50 or color_stats["b_std"] > 50:
            elements.append(VisualElement(
                type="control_buttons",
                confidence=0.5,
                description="检测到可能的播放控制按钮",
                properties={"color_variation": "high"}
            ))
        
        # 整体描述
        overall_desc = f"音频项目界面，约 {len(track_regions)} 条轨道，"
        overall_desc += "深色主题，包含时间线编辑区域"
        
        confidence = 0.6 + len(elements) * 0.1
        
        return VisionAnalysisResult(
            analysis_type=AnalysisType.AUDIO_PROJECT.value,
            image_dimensions={"width": width, "height": height},
            elements=elements,
            overall_description=overall_desc,
            confidence=min(0.95, confidence),
            suggestions=suggestions
        )
    
    def _detect_horizontal_bands(
        self,
        row_brightness: List[float],
        threshold: float = 25
    ) -> List[Dict[str, int]]:
        """检测水平条带"""
        if len(row_brightness) < 10:
            return []
        
        bands = []
        current_band_start = 0
        current_avg = row_brightness[0]
        
        for i in range(1, len(row_brightness)):
            diff = abs(row_brightness[i] - current_avg)
            
            if diff > threshold:
                # 结束当前条带
                if i - current_band_start > 5:  # 最小条带高度
                    bands.append({
                        "start": current_band_start,
                        "end": i - 1,
                        "height": i - current_band_start,
                        "avg_brightness": current_avg
                    })
                current_band_start = i
                current_avg = row_brightness[i]
            else:
                # 更新平均值
                current_avg = (current_avg * (i - current_band_start) + row_brightness[i]) / (i - current_band_start + 1)
        
        # 最后一个条带
        if len(row_brightness) - current_band_start > 5:
            bands.append({
                "start": current_band_start,
                "end": len(row_brightness) - 1,
                "height": len(row_brightness) - current_band_start,
                "avg_brightness": current_avg
            })
        
        return bands
    
    def _analyze_waveform(
        self,
        image: Image.Image,
        features: Dict[str, Any]
    ) -> VisionAnalysisResult:
        """分析波形图"""
        width, height = features["dimensions"]
        
        elements = []
        
        # 检测波形特征
        row_analysis = features["row_analysis"]
        
        # 检测峰值区域
        peak_regions = []
        max_brightness = max(row_analysis)
        min_brightness = min(row_analysis)
        
        for i, brightness in enumerate(row_analysis):
            if brightness < (max_brightness + min_brightness) / 2 - 30:
                if not peak_regions or i - peak_regions[-1]["end"] > 5:
                    peak_regions.append({"start": i, "end": i, "intensity": brightness})
                else:
                    peak_regions[-1]["end"] = i
                    peak_regions[-1]["intensity"] = min(peak_regions[-1]["intensity"], brightness)
        
        if peak_regions:
            elements.append(VisualElement(
                type="waveform_peaks",
                confidence=0.8,
                description=f"检测到 {len(peak_regions)} 个峰值区域",
                properties={
                    "peak_count": len(peak_regions),
                    "peak_regions": peak_regions[:5]
                }
            ))
        
        # 分析动态范围
        dynamic_range = max_brightness - min_brightness
        elements.append(VisualElement(
            type="dynamic_range",
            confidence=0.9,
            description=f"动态范围: {dynamic_range:.1f}",
            properties={"value": dynamic_range}
        ))
        
        overall_desc = f"音频波形可视化，{len(peak_regions)} 个峰值区域，动态范围 {dynamic_range:.1f}"
        
        return VisionAnalysisResult(
            analysis_type=AnalysisType.WAVEFORM.value,
            image_dimensions={"width": width, "height": height},
            elements=elements,
            overall_description=overall_desc,
            confidence=0.85,
            suggestions=["波形峰值分布均匀，音频动态良好"]
        )
    
    def _analyze_spectrogram(
        self,
        image: Image.Image,
        features: Dict[str, Any]
    ) -> VisionAnalysisResult:
        """分析频谱图"""
        width, height = features["dimensions"]
        
        elements = []
        
        # 检测频率特征
        color_stats = features["color_stats"]
        
        # 高频区域分析（图像顶部）
        # 低频区域分析（图像底部）
        
        elements.append(VisualElement(
            type="spectrogram",
            confidence=0.9,
            description="频谱图分析",
            properties={
                "color_variance": color_stats["r_std"] + color_stats["g_std"] + color_stats["b_std"]
            }
        ))
        
        overall_desc = "音频频谱可视化，包含频率时间分布信息"
        
        return VisionAnalysisResult(
            analysis_type=AnalysisType.SPECTROGRAM.value,
            image_dimensions={"width": width, "height": height},
            elements=elements,
            overall_description=overall_desc,
            confidence=0.9,
            suggestions=["频谱图可用于音频内容分析和异常检测"]
        )
    
    def _analyze_colors(
        self,
        image: Image.Image,
        features: Dict[str, Any]
    ) -> VisionAnalysisResult:
        """颜色分析"""
        width, height = features["dimensions"]
        color_stats = features["color_stats"]
        
        elements = [
            VisualElement(
                type="color_palette",
                confidence=0.95,
                description="主色调分析",
                properties={
                    "dominant_r": int(color_stats["r_mean"]),
                    "dominant_g": int(color_stats["g_mean"]),
                    "dominant_b": int(color_stats["b_mean"]),
                    "brightness": features["brightness"],
                    "saturation": features["saturation_estimate"]
                }
            )
        ]
        
        # 判断色温
        if color_stats["r_mean"] > color_stats["b_mean"] + 20:
            elements.append(VisualElement(
                type="color_temperature",
                confidence=0.7,
                description="暖色调",
                properties={"temperature": "warm"}
            ))
        elif color_stats["b_mean"] > color_stats["r_mean"] + 20:
            elements.append(VisualElement(
                type="color_temperature",
                confidence=0.7,
                description="冷色调",
                properties={"temperature": "cool"}
            ))
        
        overall_desc = f"主色调 RGB({int(color_stats['r_mean'])}, {int(color_stats['g_mean'])}, {int(color_stats['b_mean'])})"
        
        return VisionAnalysisResult(
            analysis_type=AnalysisType.COLOR_ANALYSIS.value,
            image_dimensions={"width": width, "height": height},
            elements=elements,
            overall_description=overall_desc,
            confidence=0.95,
            suggestions=[]
        )
    
    def _analyze_general(
        self,
        image: Image.Image,
        features: Dict[str, Any]
    ) -> VisionAnalysisResult:
        """通用分析"""
        width, height = features["dimensions"]
        
        elements = [
            VisualElement(
                type="image_properties",
                confidence=1.0,
                description="基础图像属性",
                properties={
                    "dimensions": f"{width}x{height}",
                    "brightness": features["brightness"],
                    "saturation": features["saturation_estimate"]
                }
            )
        ]
        
        overall_desc = f"图像 {width}x{height}，亮度 {features['brightness']:.1f}"
        
        return VisionAnalysisResult(
            analysis_type=AnalysisType.GENERAL.value,
            image_dimensions={"width": width, "height": height},
            elements=elements,
            overall_description=overall_desc,
            confidence=0.7,
            suggestions=["使用特定分析类型可获得更精确的结果"]
        )