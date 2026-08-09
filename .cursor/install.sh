#!/usr/bin/env bash
# Cloud Agent 环境的安装脚本：幂等地准备 Python 依赖与代码沙箱镜像。
# 该脚本在源码检出后运行，用于创建可复用的环境快照。
set -euo pipefail

# 定位到仓库根目录（本脚本位于 .cursor/ 下）
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

echo "[install] 安装系统依赖（python venv / Docker / fuse-overlayfs）..."
sudo apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq \
  python3-venv docker.io fuse-overlayfs iptables

echo "[install] 创建 venv 并安装 Python 依赖..."
if [ ! -d .venv ]; then
  python3 -m venv .venv
fi
# shellcheck disable=SC1091
. .venv/bin/activate
pip install --upgrade pip -q
pip install -r requirements.txt

echo "[install] 写入 WORKSPACE_DIR 到 .env（不覆盖已有配置）..."
mkdir -p workspace
# config.py 通过 python-dotenv 读取 .env；此处仅补充工作目录，
# 通义/和风等密钥仍来自 Cloud Agent 的 Secrets（环境变量优先，不会被覆盖）。
if [ ! -f .env ]; then
  echo "WORKSPACE_DIR=$REPO_ROOT/workspace" > .env
elif ! grep -q '^WORKSPACE_DIR=' .env; then
  echo "WORKSPACE_DIR=$REPO_ROOT/workspace" >> .env
fi

echo "[install] 预拉取代码执行沙箱镜像 python:3-slim（随快照持久化）..."
# 临时启动 dockerd 以拉取镜像；镜像文件落在 /var/lib/docker，会保留在快照中。
if ! sudo docker info >/dev/null 2>&1; then
  sudo bash -c 'nohup dockerd --storage-driver=fuse-overlayfs >/tmp/dockerd-install.log 2>&1 &'
  for _ in $(seq 1 30); do
    if sudo docker info >/dev/null 2>&1; then break; fi
    sleep 1
  done
fi
sudo docker pull python:3-slim

echo "[install] 完成。"
