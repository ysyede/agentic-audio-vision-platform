"""
Multimodal Agent - 多模态智能代理
结合视觉和音频信息进行智能分析和决策
"""
import logging
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field
from enum import Enum

from .vision_service import VisionService, VisionAnalysisResult, AnalysisType
from .image_service import ImageService

logger = logging.getLogger(__name__)


class AgentTaskType(Enum):
    AUDIO_PROJECT_ANALYSIS = "audio_project_analysis"
    MIXING_ASSIST = "mixing_assist"
    AUDIO_REPAIR_SUGGESTION = "audio_repair_suggestion"
    ASSET_CLASSIFICATION = "asset_classification"
    WORKFLOW_OPTIMIZATION = "workflow_optimization"
    QUALITY_ASSURANCE = "quality_assurance"


@dataclass
class AgentDecision:
    """代理决策"""
    task_type: str
    confidence: float
    action: str
    description: str
    parameters: Dict[str, Any] = field(default_factory=dict)
    reasoning: str = ""
    alternatives: List[str] = field(default_factory=list)


@dataclass
class MultimodalAnalysisResult:
    """多模态分析结果"""
    vision_result: Optional[VisionAnalysisResult]
    audio_context: Dict[str, Any]
    decisions: List[AgentDecision]
    overall_assessment: str
    priority_actions: List[str]
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "vision_analysis": self.vision_result.to_dict() if self.vision_result else None,
            "audio_context": self.audio_context,
            "decisions": [
                {
                    "task_type": d.task_type,
                    "confidence": d.confidence,
                    "action": d.action,
                    "description": d.description,
                    "parameters": d.parameters,
                    "reasoning": d.reasoning,
                    "alternatives": d.alternatives
                }
                for d in self.decisions
            ],
            "overall_assessment": self.overall_assessment,
            "priority_actions": self.priority_actions,
            "metadata": self.metadata
        }


class MultimodalAgent:
    """多模态智能代理"""
    
    def __init__(self, vision_service: VisionService = None, image_service: ImageService = None):
        """
        Args:
            vision_service: 视觉分析服务
            image_service: 图像处理服务
        """
        self.vision_service = vision_service or VisionService()
        self.image_service = image_service or ImageService()
    
    def analyze_audio_project(
        self,
        image_data: bytes,
        audio_context: Dict[str, Any] = None
    ) -> MultimodalAnalysisResult:
        """
        分析音频项目（图像 + 音频上下文）
        
        Args:
            image_data: 项目截图图像数据
            audio_context: 音频上下文信息（轨道数、时长、格式等）
            
        Returns:
            MultimodalAnalysisResult
        """
        audio_context = audio_context or {}
        
        # 视觉分析
        vision_result = self.vision_service.analyze(
            self.image_service.base64_to_image(
                self._bytes_to_base64(image_data)
            ) if isinstance(image_data, bytes) else image_data,
            analysis_type=AnalysisType.AUDIO_PROJECT,
            context=audio_context
        )
        
        # 生成智能决策
        decisions = self._generate_decisions(vision_result, audio_context)
        
        # 整体评估
        assessment = self._assess_project_health(vision_result, audio_context)
        
        # 优先级行动
        priority_actions = self._prioritize_actions(decisions)
        
        return MultimodalAnalysisResult(
            vision_result=vision_result,
            audio_context=audio_context,
            decisions=decisions,
            overall_assessment=assessment,
            priority_actions=priority_actions,
            metadata={"task": "audio_project_analysis"}
        )
    
    def suggest_mixing_improvements(
        self,
        image_data: bytes,
        audio_context: Dict[str, Any] = None
    ) -> MultimodalAnalysisResult:
        """
        建议混音改进
        
        Args:
            image_data: 混音器/项目截图
            audio_context: 音频上下文
            
        Returns:
            MultimodalAnalysisResult
        """
        audio_context = audio_context or {}
        
        # 视觉分析
        img = self.image_service.base64_to_image(
            self._bytes_to_base64(image_data)
        ) if isinstance(image_data, bytes) else image_data
        
        vision_result = self.vision_service.analyze(
            img,
            analysis_type=AnalysisType.AUDIO_PROJECT,
            context=audio_context
        )
        
        # 生成混音建议
        decisions = []
        
        # 基于轨道数量建议
        track_count = audio_context.get("track_count", 0)
        if track_count > 16:
            decisions.append(AgentDecision(
                task_type=AgentTaskType.MIXING_ASSIST.value,
                confidence=0.85,
                action="group_tracks",
                description="建议将轨道分组管理",
                parameters={"suggested_groups": ["Drums", "Bass", "Melody", "Vocals", "FX"]},
                reasoning=f"检测到 {track_count} 条轨道，分组可提高混音效率",
                alternatives=["使用轨道文件夹", "使用颜色编码", "使用发送通道"]
            ))
        
        # 基于视觉分析建议
        for element in vision_result.elements:
            if element.type == "track_region":
                estimated = element.properties.get("estimated_track_count", 0)
                if estimated > 12:
                    decisions.append(AgentDecision(
                        task_type=AgentTaskType.WORKFLOW_OPTIMIZATION.value,
                        confidence=0.7,
                        action="use_bus_channels",
                        description="建议使用总线通道进行并行处理",
                        parameters={"bus_types": ["Drum Bus", "Music Bus", "Vocal Bus"]},
                        reasoning="多轨道项目使用总线可简化混音流程",
                        alternatives=[]
                    ))
        
        assessment = "项目结构健康，建议进行组织优化" if decisions else "项目结构良好"
        
        return MultimodalAnalysisResult(
            vision_result=vision_result,
            audio_context=audio_context,
            decisions=decisions,
            overall_assessment=assessment,
            priority_actions=[d.description for d in decisions[:3]],
            metadata={"task": "mixing_improvements"}
        )
    
    def classify_audio_asset(
        self,
        image_data: bytes,
        audio_context: Dict[str, Any] = None
    ) -> MultimodalAnalysisResult:
        """
        分类音频资产
        
        Args:
            image_data: 波形图或频谱图
            audio_context: 音频上下文
            
        Returns:
            MultimodalAnalysisResult
        """
        audio_context = audio_context or {}
        
        # 判断图像类型
        img = self.image_service.base64_to_image(
            self._bytes_to_base64(image_data)
        ) if isinstance(image_data, bytes) else image_data
        
        # 尝试波形分析
        vision_result = self.vision_service.analyze(
            img,
            analysis_type=AnalysisType.WAVEFORM,
            context=audio_context
        )
        
        # 分类决策
        decisions = []
        
        # 基于波形特征分类
        for element in vision_result.elements:
            if element.type == "waveform_peaks":
                peak_count = element.properties.get("peak_count", 0)
                if peak_count > 100:
                    decisions.append(AgentDecision(
                        task_type=AgentTaskType.ASSET_CLASSIFICATION.value,
                        confidence=0.8,
                        action="classify_as_drum_loop",
                        description="建议分类为鼓循环",
                        parameters={"category": "drums", "subgenre": "loop"},
                        reasoning=f"高频率峰值 ({peak_count}) 表明节奏性内容",
                        alternatives=["classify_as_percussion", "classify_as_rhythmic_fx"]
                    ))
                elif peak_count > 20:
                    decisions.append(AgentDecision(
                        task_type=AgentTaskType.ASSET_CLASSIFICATION.value,
                        confidence=0.7,
                        action="classify_as_melodic",
                        description="建议分类为旋律性音频",
                        parameters={"category": "melody", "subgenre": "instrumental"},
                        reasoning="中等峰值密度表明旋律内容",
                        alternatives=["classify_as_bass", "classify_as_ambience"]
                    ))
        
        # 基于动态范围
        for element in vision_result.elements:
            if element.type == "dynamic_range":
                dr = element.properties.get("value", 0)
                if dr > 150:
                    decisions.append(AgentDecision(
                        task_type=AgentTaskType.QUALITY_ASSURANCE.value,
                        confidence=0.75,
                        action="flag_for_compression",
                        description="建议进行压缩处理",
                        parameters={"suggested_ratio": "4:1", "target_dr": "10-12"},
                        reasoning=f"高动态范围 ({dr:.1f}) 可能需要压缩",
                        alternatives=["apply_limiting", "manual_leveling"]
                    ))
        
        overall = "资产分类完成" if decisions else "需要更多上下文进行准确分类"
        
        return MultimodalAnalysisResult(
            vision_result=vision_result,
            audio_context=audio_context,
            decisions=decisions,
            overall_assessment=overall,
            priority_actions=[d["description"] for d in decisions[:2]] if decisions else [],
            metadata={"task": "asset_classification"}
        )
    
    def _generate_decisions(
        self,
        vision_result: VisionAnalysisResult,
        audio_context: Dict[str, Any]
    ) -> List[AgentDecision]:
        """生成智能决策"""
        decisions = []
        
        # 轨道管理建议
        for element in vision_result.elements:
            if element.type == "track_region":
                count = element.properties.get("estimated_track_count", 0)
                if count > 20:
                    decisions.append(AgentDecision(
                        task_type=AgentTaskType.WORKFLOW_OPTIMIZATION.value,
                        confidence=0.9,
                        action="use_track_folders",
                        description="强烈建议使用轨道文件夹",
                        parameters={"suggested_structure": "instrument_type"},
                        reasoning=f"{count} 条轨道需要更好的组织",
                        alternatives=["color_coding", "naming_convention"]
                    ))
        
        # 质量检查
        if vision_result.confidence < 0.5:
            decisions.append(AgentDecision(
                task_type=AgentTaskType.QUALITY_ASSURANCE.value,
                confidence=0.6,
                action="review_screenshot",
                description="建议检查截图质量",
                parameters={"reason": "low_analysis_confidence"},
                reasoning="视觉分析置信度较低",
                alternatives=["provide_better_screenshot", "use_audio_metadata"]
            ))
        
        return decisions
    
    def _assess_project_health(
        self,
        vision_result: VisionAnalysisResult,
        audio_context: Dict[str, Any]
    ) -> str:
        """评估项目健康状态"""
        issues = []
        positives = []
        
        # 检查轨道数量
        for element in vision_result.elements:
            if element.type == "track_region":
                count = element.properties.get("estimated_track_count", 0)
                if count > 30:
                    issues.append("轨道数量过多")
                elif count > 0:
                    positives.append(f"包含 {count} 条轨道")
        
        # 检查置信度
        if vision_result.confidence >= 0.8:
            positives.append("界面结构清晰")
        elif vision_result.confidence < 0.5:
            issues.append("界面识别困难")
        
        # 综合评估
        if len(issues) > len(positives):
            return "项目需要优化组织和管理"
        elif len(positives) > 0:
            return f"项目结构良好: {', '.join(positives)}"
        else:
            return "项目状态未知，需要更多信息"
    
    def _prioritize_actions(self, decisions: List[AgentDecision]) -> List[str]:
        """优先级排序行动"""
        # 按置信度排序
        sorted_decisions = sorted(decisions, key=lambda d: d.confidence, reverse=True)
        return [d.description for d in sorted_decisions[:5]]
    
    def _bytes_to_base64(self, data: bytes) -> str:
        """字节转 Base64"""
        import base64
        return base64.b64encode(data).decode("utf-8")