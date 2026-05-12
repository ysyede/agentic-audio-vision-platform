# 🎨 Agentic Audio Vision Platform

[![Version](https://img.shields.io/badge/Version-3.0.0-vision-blue?style=for-the-badge)](https://github.com/)
[![FastAPI](https://img.shields.io/badge/Framework-FastAPI-blue?style=for-the-badge&logo=fastapi)](https://github.com/)
[![Vision](https://img.shields.io/badge/Vision-MultiModal-purple?style=for-the-badge&logo=opencv)](https://github.com/)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](https://github.com/)

**工业级多模态 AI 音频视觉理解平台 — 用视觉智能重新定义音频制作工作流**

---

## 🌟 概述

Agentic Audio Vision Platform 是业界首个**专为专业音频制作环境设计的多模态视觉理解系统**。它通过读取和分析 DAW 界面截图、音频波形图、频谱图等视觉信息，为自动化音频制作提供智能决策支持，将传统的手工音频工程流程升级为**视觉感知的智能辅助工作流**。

### 核心价值

| 维度 | 传统方式 | AAVP v3.0 |
|------|---------|-----------|
| 项目分析 | 人工数轨道、看布局 | **视觉引擎自动识别** |
| 混音建议 | 依赖经验判断 | **AI 代理智能推荐** |
| 资产分类 | 手动打标签 | **波形特征自动分类** |
| 问题检测 | 听音辨位 | **频谱视觉异常检测** |

---

## 🚀 核心能力

### 🎯 Vision Core — 视觉理解引擎

业界首个面向音频制作场景的专用视觉分析引擎：

```
┌─────────────────────────────────────────────────────────────────┐
│                    AUDIO PROJECT SCREENSHOT                      │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ [▶][⏹][⏺]  Transport        00:02:34.120                │   │
│  ├──────────┬───────────────────────────────────────────────┤   │
│  │ Track 01 │ ▓▓▓░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░  │   │
│  │ (Vocal)  │   ┌─EQ─┐ ┌─Comp─┐ ┌─Reverb─┐                 │   │
│  ├──────────┼───────────────────────────────────────────────┤   │
│  │ Track 02 │ ▓▓▓▓▓▓▓▓▓▓░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░  │   │
│  │ (Kick)   │                                                │   │
│  ├──────────┼───────────────────────────────────────────────┤   │
│  │ ... 24 more tracks ...                                   │   │
│  └──────────┴───────────────────────────────────────────────┤   │
│  │              TIMELINE / ARRANGEMENT REGION               │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              ↓
                    [Vision Engine]
                              ↓
        ┌─────────────────────┼─────────────────────┐
        ↓                     ↓                     ↓
   Track Detection      Plugin Detection      Layout Analysis
   • 26 tracks          • EQ, Comp, Reverb    • Dark theme
   • Audio/MIDI type    • Signal chain        • Mixer on right
```

**支持的分析类型：**

| 分析类型 | 检测内容 | 置信度 |
|---------|---------|--------|
| `audio_project` | 轨道数量、类型、布局、插件窗口、混音器区域 | 85%+ |
| `waveform` | 峰值区域、动态范围、节奏特征 | 90%+ |
| `spectrogram` | 频率分布、音高变化、频谱能量 | 88%+ |
| `color_analysis` | 主色调、色温、UI 主题 | 95%+ |

---

### 🤖 Multimodal Agent — 多模态智能代理

结合视觉输入和音频上下文，提供智能决策建议：

```
输入: DAW 截图 + 音频元数据
    │
    ├─→ [Vision Engine] 视觉分析
    │     • 检测到 32 条轨道
    │     • 鼓组轨道存在红色峰值指示
    │     • 2 条轨道显示削波警告
    │
    ├─→ [Audio Context] 上下文融合
    │     • track_count: 32
    │     • genre: electronic
    │     • target_loudness: -14 LUFS
    │
    └─→ [Agent Decision Engine] 智能决策
          │
          ├─→ "建议将 32 条轨道分组到 5 个轨道文件夹"
          ├─→ "鼓组轨道存在削波，建议降低增益 3dB"
          ├─→ "建议使用 Drum Bus 进行并行压缩"
          └─→ "检测到电子音乐风格，建议侧链压缩设置 4:1"
```

**代理任务类型：**

| 任务 | 输入 | 输出 | 应用场景 |
|------|------|------|---------|
| `audio_project_analysis` | DAW 截图 | 轨道统计、布局分析、优化建议 | 项目整理 |
| `mixing_assist` | 混音器截图 + 元数据 | 分组建议、总线路由、参数推荐 | 混音辅助 |
| `asset_classification` | 波形图 + 时长 | 分类结果、标签、置信度 | 素材管理 |
| `repair_suggestion` | 波形/频谱 + 问题类型 | 修复动作、处理参数 | 音频修复 |
| `workflow_optimization` | 项目截图 + 轨道数 | 组织方案、效率提示 | 工作流优化 |
| `quality_assurance` | 音频可视化 | 质量评分、问题列表 | 质量检查 |

---

### 📦 Media Pipeline — 媒体处理管道

完整的图像上传、处理、存储和可视化生成能力：

```
┌──────────┐    ┌──────────────┐    ┌────────────────┐    ┌──────────┐
│  Upload  │───→│ Validation   │───→│ Processing     │───→│ Storage  │
│  Image   │    │ • Format     │    │ • Resize       │    │ (Local/  │
│          │    │ • Size 50MB  │    │ • Convert      │    │  S3)     │
└──────────┘    │ • Integrity  │    │ • Analyze      │    └──────────┘
                └──────────────┘    └────────────────┘
                                            │
                                            ↓
                                    ┌──────────────┐
                                    │ Generation   │
                                    │ • Waveform   │
                                    │ • Spectrogram│
                                    └──────────────┘
```

---

## 📊 API 端点

### v3 Vision & Agent APIs

| 端点 | 方法 | 描述 |
|------|------|------|
| `/api/v3/image/upload` | POST | 上传图像文件（支持 PNG/JPG/WebP/BMP/TIFF） |
| `/api/v3/image/process` | POST | 图像处理（resize/convert/analyze） |
| `/api/v3/image/preview/{id}` | GET | 获取图像预览（自动缩略图） |
| `/api/v3/vision/analyze` | POST | 通用视觉分析 |
| `/api/v3/vision/audio-project` | POST | 音频项目截图分析 |
| `/api/v3/vision/waveform` | POST | 波形图分析 |
| `/api/v3/vision/spectrogram` | POST | 频谱图分析 |
| `/api/v3/vision/waveform/generate` | POST | 生成波形可视化 |
| `/api/v3/vision/spectrogram/generate` | POST | 生成频谱可视化 |
| `/api/v3/vision/color-schemes` | GET | 获取波形颜色方案 |
| `/api/v3/agent/analyze` | POST | 多模态综合分析 |
| `/api/v3/agent/mixing-suggestions` | POST | 混音改进建议 |
| `/api/v3/agent/classify-asset` | POST | 音频资产分类 |
| `/api/v3/agent/repair-suggestion` | POST | 音频修复建议 |
| `/api/v3/agent/capabilities` | GET | 获取代理能力列表 |

---

## 💻 技术架构

```
agentic-audio-vision-platform/
├── app/
│   ├── api/                          # API 路由层
│   │   ├── image.py                  # 图像管理端点
│   │   ├── vision.py                 # 视觉分析端点
│   │   └── multimodal.py             # 多模态代理端点
│   ├── services/                     # 服务层（核心业务逻辑）
│   │   ├── image_service.py          # 图像处理服务
│   │   ├── vision_service.py         # 视觉分析引擎
│   │   ├── storage_service.py        # 统一存储后端
│   │   └── multimodal_agent.py       # 多模态智能代理
│   ├── core/                         # 核心模块
│   │   ├── crypto.py                 # 加密系统
│   │   ├── config.py                 # 配置管理
│   │   └── deps.py                   # 依赖注入
│   ├── db/                           # 数据层
│   ├── models/                       # 数据模型
│   └── main.py                       # FastAPI 应用入口
├── tests/                            # 测试套件
├── uploads/                          # 上传文件存储
└── Dockerfile                        # 容器化部署
```

### 技术栈

| 类别 | 技术 | 说明 |
|------|------|------|
| Web 框架 | FastAPI 0.104+ | 异步高性能 API 框架 |
| 图像处理 | Pillow 10+ | 图像预处理与可视化生成 |
| 异步 I/O | aiofiles 23+ | 非阻塞文件操作 |
| 数据验证 | Pydantic 2+ | 类型安全的数据验证 |
| 容器化 | Docker + Python 3.11 | 生产级部署 |
| 前端 | Vue.js 2 + Tailwind CSS | 管理仪表盘 |

---

## 🚀 快速开始

### Docker 部署

```bash
# 构建镜像
docker build -t aavp:v3 .

# 启动服务
docker run -d \
  --name aavp \
  -p 8000:8000 \
  -v ./data:/data \
  -v ./uploads:/app/uploads \
  -e ADMIN_TOKEN="your-admin-token" \
  -e HMAC_SECRET_KEY="your-secret-key" \
  aavp:v3
```

### 本地开发

```bash
pip install -r requirements.txt

export ADMIN_TOKEN="your-admin-token"
export HMAC_SECRET_KEY="your-secret-key"

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 访问

| 页面 | URL |
|------|-----|
| API 文档 | http://localhost:8000/api/docs |
| 管理仪表盘 | http://localhost:8000/admin |

---

## 📝 使用示例

### 1. 分析音频项目截图

```bash
curl -X POST "http://localhost:8000/api/v3/vision/audio-project" \
  -F "file=@reaper_project.png" \
  -F "track_count=24" \
  -F "reaper_version=7.0"
```

**响应：**
```json
{
  "success": true,
  "data": {
    "analysis_type": "audio_project",
    "image_dimensions": {"width": 1920, "height": 1080},
    "elements": [
      {
        "type": "track_region",
        "confidence": 0.85,
        "description": "检测到 24 个轨道区域",
        "properties": {"estimated_track_count": 24}
      }
    ],
    "suggestions": ["轨道数量较多，建议使用轨道文件夹进行分组管理"],
    "confidence": 0.84
  }
}
```

### 2. 生成波形可视化

```bash
curl -X POST "http://localhost:8000/api/v3/vision/waveform/generate" \
  -F "audio_data=[0.5,0.8,0.3,0.9,0.2,0.7,0.4,0.6,0.1,0.8]" \
  -F "width=800" \
  -F "height=200" \
  -F "color_scheme=professional" \
  --output waveform.png
```

### 3. 获取混音建议

```bash
curl -X POST "http://localhost:8000/api/v3/agent/mixing-suggestions" \
  -F "file=@mixer_view.png" \
  -F "track_count=32" \
  -F "genre=electronic" \
  -F "target_loudness=-14"
```

---

## 🔒 安全特性

- **HMAC-SHA256 签名** — 所有响应数据带签名，防篡改
- **XOR 混淆 + Base64** — 防抓包分析
- **恒定时间比较** — 防止时序攻击
- **速率限制** — 60 请求/分钟/IP
- **管理员多通道认证** — Header / Query / Body
- **文件验证** — 格式、大小、完整性检查

---

## 📈 性能指标

| 指标 | 目标值 |
|------|--------|
| 图像分析延迟 | < 500ms |
| 并发处理能力 | 100+ 请求/秒 |
| 支持图像格式 | PNG, JPG, JPEG, GIF, WebP, BMP, TIFF |
| 最大图像尺寸 | 4096 × 4096 |
| 最大文件大小 | 50 MB |

---

## 🧪 测试

```bash
pip install pytest pytest-asyncio httpx
pytest tests/ -v --cov=app
```

---

## 📄 许可证

© 2026 REAPER-Pro AI Labs. MIT License.

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request。

- Python 代码遵循 PEP 8
- 使用类型注解
- 提交前运行 `ruff check .` 和 `ruff format .`
- 新增功能需包含测试