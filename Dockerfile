FROM python:3.10-slim

WORKDIR /app

# Docker CLI：通过挂载的 docker.sock 在宿主机容器中执行代码
RUN apt-get update \
    && apt-get install -y --no-install-recommends docker.io \
    && rm -rf /var/lib/apt/lists/*

# 先安装依赖（缓存友好）
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# 再复制代码
COPY . /app

ENV PYTHONPATH=/app/src

CMD ["python", "src/runner.py"]