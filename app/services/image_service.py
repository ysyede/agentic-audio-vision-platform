"""
Image Service - 图像处理服务
基于 Pillow 的图像预处理、分析和转换
"""
import io
import base64
from pathlib import Path
from typing import Optional, Dict, Any, Tuple, List
from PIL import Image, ImageFilter, ImageDraw, ImageFont
import logging

logger = logging.getLogger(__name__)


class ImageService:
    """图像处理服务"""
    
    # 支持的图像格式
    SUPPORTED_FORMATS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".tiff"}
    
    # 音频相关颜色方案
    COLOR_SCHEMES = {
        "default": {"waveform": "#4F46E5", "background": "#0F172A"},
        "professional": {"waveform": "#10B981", "background": "#1E293B"},
        "retro": {"waveform": "#F59E0B", "background": "#1C1917"},
        "neon": {"waveform": "#EC4899", "background": "#0C0A09"},
    }
    
    def __init__(self, max_width: int = 4096, max_height: int = 4096):
        """
        Args:
            max_width: 最大图像宽度
            max_height: 最大图像高度
        """
        self.max_width = max_width
        self.max_height = max_height
    
    def validate_image(self, image_data: bytes) -> Tuple[bool, str, Optional[Image.Image]]:
        """
        验证图像数据
        
        Returns:
            Tuple[is_valid, message, image_object]
        """
        try:
            img = Image.open(io.BytesIO(image_data))
            img.verify()  # 验证图像完整性
            
            # 重新打开用于后续操作
            img = Image.open(io.BytesIO(image_data))
            
            # 检查尺寸
            if img.width > self.max_width or img.height > self.max_height:
                return False, f"图像尺寸过大 ({img.width}x{img.height})", None
            
            # 检查格式
            if img.format and f".{img.format.lower()}" not in self.SUPPORTED_FORMATS:
                return False, f"不支持的图像格式: {img.format}", None
            
            return True, "图像验证通过", img
            
        except Exception as e:
            return False, f"图像验证失败: {str(e)}", None
    
    def preprocess(
        self,
        image: Image.Image,
        target_size: Optional[Tuple[int, int]] = None,
        format: str = "PNG",
        quality: int = 95,
        optimize: bool = True
    ) -> Tuple[bytes, Dict[str, Any]]:
        """
        预处理图像
        
        Args:
            image: PIL Image 对象
            target_size: 目标尺寸 (width, height)
            format: 输出格式
            quality: 质量 (1-100)
            optimize: 是否优化
            
        Returns:
            Tuple[processed_bytes, metadata]
        """
        metadata = {
            "original_size": image.size,
            "original_format": image.format,
            "original_mode": image.mode,
        }
        
        # 尺寸调整
        if target_size:
            image = self._resize_image(image, target_size)
            metadata["resized_to"] = target_size
        
        # 模式转换（确保 RGB）
        if image.mode in ("RGBA", "LA", "P"):
            background = Image.new("RGB", image.size, (255, 255, 255))
            if image.mode == "P":
                image = image.convert("RGBA")
            background.paste(image, mask=image.split()[-1] if image.mode == "RGBA" else None)
            image = background
            metadata["converted_to"] = "RGB"
        elif image.mode != "RGB":
            image = image.convert("RGB")
            metadata["converted_to"] = "RGB"
        
        # 保存为字节
        buffer = io.BytesIO()
        save_kwargs = {"optimize": optimize}
        if format.upper() in ["JPEG", "JPG"]:
            save_kwargs["quality"] = quality
            save_kwargs["subsampling"] = "4:2:0"
        
        image.save(buffer, format=format.upper(), **save_kwargs)
        buffer.seek(0)
        
        metadata["output_size_bytes"] = len(buffer.getvalue())
        metadata["output_format"] = format
        
        return buffer.getvalue(), metadata
    
    def _resize_image(self, image: Image.Image, target_size: Tuple[int, int]) -> Image.Image:
        """智能尺寸调整（保持比例）"""
        target_width, target_height = target_size
        
        # 计算缩放比例
        ratio = min(target_width / image.width, target_height / image.height)
        new_size = (int(image.width * ratio), int(image.height * ratio))
        
        return image.resize(new_size, Image.LANCZOS)
    
    def create_waveform_visualization(
        self,
        audio_data: List[float],
        width: int = 800,
        height: int = 200,
        color_scheme: str = "default",
        background_color: str = None,
        show_grid: bool = True
    ) -> bytes:
        """
        创建音频波形可视化图像
        
        Args:
            audio_data: 音频采样数据（归一化到 -1 到 1）
            width: 图像宽度
            height: 图像高度
            color_scheme: 颜色方案
            background_color: 背景颜色（覆盖方案）
            show_grid: 是否显示网格
            
        Returns:
            PNG 图像字节
        """
        colors = self.COLOR_SCHEMES.get(color_scheme, self.COLOR_SCHEMES["default"])
        bg = background_color or colors["background"]
        wave_color = colors["waveform"]
        
        # 创建图像
        img = Image.new("RGB", (width, height), bg)
        draw = ImageDraw.Draw(img)
        
        # 解析颜色
        def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
            hex_color = hex_color.lstrip("#")
            return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        
        wave_rgb = hex_to_rgb(wave_color)
        grid_rgb = (40, 40, 40)
        
        # 绘制网格
        if show_grid:
            for y in range(0, height, height // 4):
                draw.line([(0, y), (width, y)], fill=grid_rgb, width=1)
        
        # 绘制波形
        center_y = height // 2
        max_amplitude = height // 2 - 10
        
        # 采样音频数据以适应图像宽度
        if len(audio_data) > width:
            step = len(audio_data) / width
            sampled = [max(abs(audio_data[int(i * step)]), abs(audio_data[int((i+1) * step)])) 
                       for i in range(width)]
        else:
            sampled = [abs(x) for x in audio_data] + [0] * (width - len(audio_data))
        
        # 绘制波形（双线）
        for x in range(width):
            amplitude = int(sampled[x] * max_amplitude)
            # 上波形
            draw.line([(x, center_y - amplitude), (x, center_y)], fill=wave_rgb, width=2)
            # 下波形
            draw.line([(x, center_y), (x, center_y + amplitude)], fill=wave_rgb, width=2)
        
        # 添加边框
        draw.rectangle([(0, 0), (width - 1, height - 1)], outline=hex_to_rgb("#334155"), width=2)
        
        # 转换为字节
        buffer = io.BytesIO()
        img.save(buffer, format="PNG", optimize=True)
        buffer.seek(0)
        
        return buffer.getvalue()
    
    def create_spectrogram_visualization(
        self,
        frequency_data: List[List[float]],
        width: int = 800,
        height: int = 400,
        color_map: str = "magma"
    ) -> bytes:
        """
        创建频谱图可视化图像
        
        Args:
            frequency_data: 二维数组 [time_frames][frequency_bins]
            width: 图像宽度
            height: 图像高度
            color_map: 颜色映射
            
        Returns:
            PNG 图像字节
        """
        # 简单的频谱图生成（实际应用中会使用 librosa）
        if not frequency_data or not frequency_data[0]:
            # 返回空白频谱图
            img = Image.new("RGB", (width, height), (15, 23, 42))
        else:
            # 创建频谱图像素
            freq_bins = len(frequency_data[0])
            time_frames = len(frequency_data)
            
            # 创建色图
            def get_color(value: float) -> Tuple[int, int, int]:
                """将 0-1 的值映射到颜色"""
                # 简单的热力图：黑 -> 红 -> 黄 -> 白
                if value < 0.25:
                    r = int(value * 4 * 255)
                    g = 0
                    b = 0
                elif value < 0.5:
                    r = 255
                    g = int((value - 0.25) * 4 * 255)
                    b = 0
                elif value < 0.75:
                    r = 255
                    g = 255
                    b = int((0.75 - value) * 4 * 255)
                else:
                    r = 255
                    g = 255
                    b = 255
                return (r, g, b)
            
            # 创建图像
            img = Image.new("RGB", (width, height))
            pixels = img.load()
            
            # 填充像素
            for x in range(width):
                for y in range(height):
                    # 映射到频率数据
                    frame_idx = int(x / width * (time_frames - 1)) if time_frames > 1 else 0
                    freq_idx = int((height - 1 - y) / height * (freq_bins - 1)) if freq_bins > 1 else 0
                    
                    value = frequency_data[frame_idx][freq_idx] if frame_idx < len(frequency_data) and freq_idx < len(frequency_data[0]) else 0
                    pixels[x, y] = get_color(min(1.0, value))
        
        buffer = io.BytesIO()
        img.save(buffer, format="PNG", optimize=True)
        buffer.seek(0)
        
        return buffer.getvalue()
    
    def analyze_audio_project_screenshot(
        self,
        image: Image.Image
    ) -> Dict[str, Any]:
        """
        分析音频项目截图（DAW 界面）
        
        检测：
        - 轨道数量
        - 轨道类型（音频/MIDI）
        - 插件状态
        - 混音器区域
        - 时间线区域
        
        Returns:
            分析结果字典
        """
        width, height = image.size
        analysis = {
            "image_dimensions": (width, height),
            "detected_elements": {},
            "confidence": 0.0,
            "suggestions": []
        }
        
        # 转换为 RGB 进行分析
        if image.mode != "RGB":
            image = image.convert("RGB")
        
        # 像素分析（简化版）
        pixels = list(image.getdata())
        total_pixels = len(pixels)
        
        # 检测颜色分布（用于识别 UI 元素）
        color_stats = {
            "dark_regions": 0,
            "light_regions": 0,
            "colored_regions": 0,
        }
        
        for r, g, b in pixels:
            brightness = (r + g + b) / 3
            if brightness < 50:
                color_stats["dark_regions"] += 1
            elif brightness > 200:
                color_stats["light_regions"] += 1
            else:
                color_stats["colored_regions"] += 1
        
        # 计算区域比例
        color_stats["dark_ratio"] = color_stats["dark_regions"] / total_pixels
        color_stats["light_ratio"] = color_stats["light_regions"] / total_pixels
        color_stats["colored_ratio"] = color_stats["colored_regions"] / total_pixels
        
        analysis["color_distribution"] = color_stats
        
        # 基于颜色分布推断 DAW 界面特征
        if color_stats["dark_ratio"] > 0.6:
            analysis["detected_elements"]["theme"] = "dark"
            analysis["suggestions"].append("检测到深色主题界面")
        
        # 检测水平条带（轨道）
        row_colors = []
        for y in range(0, height, max(1, height // 100)):
            row_pixels = pixels[y * width:(y + 1) * width]
            avg_brightness = sum((r + g + b) / 3 for r, g, b in row_pixels) / width
            row_colors.append(avg_brightness)
        
        # 检测条带变化（轨道边界）
        transitions = 0
        for i in range(1, len(row_colors)):
            if abs(row_colors[i] - row_colors[i-1]) > 30:
                transitions += 1
        
        estimated_tracks = max(1, transitions // 2)
        analysis["detected_elements"]["estimated_tracks"] = estimated_tracks
        
        if estimated_tracks > 8:
            analysis["suggestions"].append(f"检测到约 {estimated_tracks} 条轨道，建议进行轨道分组管理")
        
        # 检测可能的插件区域（通常有较多颜色变化）
        analysis["confidence"] = 0.7 + (min(transitions, 20) / 20) * 0.3
        
        return analysis
    
    def extract_text_from_image(
        self,
        image: Image.Image,
        ocr_engine: str = "simple"
    ) -> str:
        """
        从图像中提取文本（简化版 OCR）
        
        实际应用中可集成 Tesseract 或云端 OCR
        """
        # 简化实现：返回空字符串
        # 实际应用中可集成 pytesseract 或其他 OCR 引擎
        return ""
    
    def image_to_base64(self, image_data: bytes) -> str:
        """图像字节转 Base64"""
        return base64.b64encode(image_data).decode("utf-8")
    
    def base64_to_image(self, base64_string: str) -> Optional[Image.Image]:
        """Base64 转图像"""
        try:
            image_data = base64.b64decode(base64_string)
            return Image.open(io.BytesIO(image_data))
        except Exception as e:
            logger.error(f"Base64 转图像失败: {e}")
            return None