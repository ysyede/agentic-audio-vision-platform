FROM python:3.11-slim

WORKDIR /app

# 安装系统依赖（图像处理需要）
RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# 先安装依赖以利用缓存
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制源码、静态资源及主入口
COPY app/ ./app/
COPY static/ ./static/
COPY admin.html requirements.txt ./

# 创建数据目录
RUN mkdir -p /data static uploads/images uploads/audio uploads/waveforms uploads/spectrograms uploads/temp uploads/assets

# 数据库和媒体持久化挂载点
VOLUME ["/data", "/app/uploads"]

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
