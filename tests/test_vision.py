"""
Agentic Audio Vision Platform v3.0 - 测试套件
"""
import pytest
import io
import json
from PIL import Image


class TestImageService:
    """图像处理服务测试"""
    
    @pytest.fixture
    def image_service(self):
        from app.services import ImageService
        return ImageService()
    
    @pytest.fixture
    def test_image(self):
        """创建测试图像"""
        img = Image.new("RGB", (100, 100), color=(100, 150, 200))
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        return buffer.getvalue()
    
    def test_validate_valid_image(self, image_service, test_image):
        """验证有效图像"""
        is_valid, msg, img = image_service.validate_image(test_image)
        assert is_valid is True
        assert img is not None
        assert img.width == 100
        assert img.height == 100
    
    def test_validate_invalid_data(self, image_service):
        """验证无效数据"""
        is_valid, msg, img = image_service.validate_image(b"not an image")
        assert is_valid is False
        assert img is None
    
    def test_preprocess_resize(self, image_service, test_image):
        """测试图像缩放"""
        img = Image.open(io.BytesIO(test_image))
        processed, metadata = image_service.preprocess(
            img,
            target_size=(50, 50),
            format="PNG"
        )
        assert len(processed) > 0
        assert metadata["resized_to"] == (50, 50)
    
    def test_create_waveform(self, image_service):
        """测试波形生成"""
        audio_data = [0.5, 0.8, 0.3, 0.9, 0.2] * 100
        waveform = image_service.create_waveform_visualization(
            audio_data=audio_data,
            width=500,
            height=100
        )
        assert len(waveform) > 0
        
        # 验证生成的图像
        img = Image.open(io.BytesIO(waveform))
        assert img.width == 500
        assert img.height == 100
    
    def test_color_schemes(self, image_service):
        """测试颜色方案"""
        assert "default" in image_service.COLOR_SCHEMES
        assert "professional" in image_service.COLOR_SCHEMES
        assert "retro" in image_service.COLOR_SCHEMES
        assert "neon" in image_service.COLOR_SCHEMES


class TestVisionService:
    """视觉分析服务测试"""
    
    @pytest.fixture
    def vision_service(self):
        from app.services import VisionService
        return VisionService()
    
    @pytest.fixture
    def test_image(self):
        """创建测试图像"""
        img = Image.new("RGB", (200, 200), color=(30, 40, 50))
        return img
    
    def test_general_analysis(self, vision_service, test_image):
        """测试通用分析"""
        from app.services import AnalysisType
        result = vision_service.analyze(test_image, AnalysisType.GENERAL)
        
        assert result.analysis_type == "general"
        assert result.image_dimensions["width"] == 200
        assert result.image_dimensions["height"] == 200
        assert len(result.elements) > 0
        assert result.confidence >= 0.0
    
    def test_audio_project_analysis(self, vision_service, test_image):
        """测试音频项目分析"""
        from app.services import AnalysisType
        result = vision_service.analyze(
            test_image,
            AnalysisType.AUDIO_PROJECT,
            context={"provided_track_count": 16}
        )
        
        assert result.analysis_type == "audio_project"
        assert isinstance(result.elements, list)
        assert isinstance(result.suggestions, list)
    
    def test_color_analysis(self, vision_service, test_image):
        """测试颜色分析"""
        from app.services import AnalysisType
        result = vision_service.analyze(test_image, AnalysisType.COLOR_ANALYSIS)
        
        assert result.analysis_type == "color_analysis"
        assert len(result.elements) > 0
        # 检查颜色元素
        color_element = next(
            (e for e in result.elements if e.type == "color_palette"),
            None
        )
        assert color_element is not None


class TestMultimodalAgent:
    """多模态代理测试"""
    
    @pytest.fixture
    def agent(self):
        from app.services import MultimodalAgent
        return MultimodalAgent()
    
    @pytest.fixture
    def test_image(self):
        """创建测试图像"""
        img = Image.new("RGB", (300, 200), color=(20, 30, 40))
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        return buffer.getvalue()
    
    def test_audio_project_analysis(self, agent, test_image):
        """测试音频项目分析"""
        audio_context = {"track_count": 24, "duration_seconds": 180}
        result = agent.analyze_audio_project(test_image, audio_context)
        
        assert result.vision_result is not None
        assert isinstance(result.decisions, list)
        assert isinstance(result.priority_actions, list)
        assert len(result.overall_assessment) > 0
    
    def test_mixing_suggestions(self, agent, test_image):
        """测试混音建议"""
        audio_context = {"track_count": 32, "genre": "electronic"}
        result = agent.suggest_mixing_improvements(test_image, audio_context)
        
        assert result.vision_result is not None
        # 32 轨道应触发分组建议
        group_decisions = [
            d for d in result.decisions 
            if d.action == "group_tracks"
        ]
        assert len(group_decisions) > 0
    
    def test_asset_classification(self, agent, test_image):
        """测试资产分类"""
        # 创建模拟波形数据
        audio_context = {"duration_seconds": 4.0}
        result = agent.classify_audio_asset(test_image, audio_context)
        
        assert result.vision_result is not None
        assert isinstance(result.decisions, list)


class TestStorageService:
    """存储服务测试"""
    
    @pytest.fixture
    def storage(self, tmp_path):
        from app.services import StorageService
        return StorageService(base_path=str(tmp_path))
    
    @pytest.fixture
    def test_image_bytes(self):
        img = Image.new("RGB", (50, 50), color=(100, 100, 100))
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        return buffer.getvalue()
    
    @pytest.mark.asyncio
    async def test_save_and_retrieve(self, storage, test_image_bytes):
        """测试保存和检索"""
        from fastapi import UploadFile
        
        file = UploadFile(
            filename="test.png",
            file=io.BytesIO(test_image_bytes)
        )
        
        file_id, file_path, saved_path = await storage.save_upload(
            file,
            subdir="images",
            allowed_extensions={".png"}
        )
        
        assert file_id.startswith("img_")
        assert saved_path.exists()
        
        # 检索
        retrieved = await storage.get_file(file_id, subdir="images")
        assert retrieved is not None
        assert len(retrieved) > 0
    
    def test_get_storage_stats(self, storage, tmp_path):
        """测试存储统计"""
        stats = storage.get_storage_stats()
        
        assert "total_size_bytes" in stats
        assert "file_counts" in stats
        assert "total_size_mb" in stats


class TestAPIEndpoints:
    """API 端点测试"""
    
    @pytest.fixture
    def client(self):
        from fastapi.testclient import TestClient
        from app.main import app
        return TestClient(app)
    
    def test_health_check(self, client):
        """测试健康检查"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "active"
        assert "version" in data
    
    def test_get_color_schemes(self, client):
        """测试颜色方案端点"""
        response = client.get("/api/v3/vision/color-schemes")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "default" in data["data"]
    
    def test_get_agent_capabilities(self, client):
        """测试代理能力端点"""
        response = client.get("/api/v3/agent/capabilities")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert len(data["data"]["tasks"]) > 0
    
    def test_get_storage_stats(self, client):
        """测试存储统计端点"""
        response = client.get("/media/storage/stats")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True


# 运行测试
if __name__ == "__main__":
    pytest.main([__file__, "-v"])