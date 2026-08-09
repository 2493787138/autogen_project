#!/usr/bin/env bash
# Cloud Agent 每次启动时运行：确保 Docker 守护进程可用。
# File 子系统的代码执行器（DockerCommandLineCodeExecutor）依赖本机 Docker。
set -euo pipefail

echo "[start] 检查 Docker 守护进程..."
if sudo docker info >/dev/null 2>&1; then
  echo "[start] dockerd 已在运行。"
else
  echo "[start] 启动 dockerd（fuse-overlayfs 存储驱动）..."
  sudo bash -c 'nohup dockerd --storage-driver=fuse-overlayfs >/var/log/dockerd.log 2>&1 &'
  for _ in $(seq 1 30); do
    if sudo docker info >/dev/null 2>&1; then break; fi
    sleep 1
  done
fi

# 放开 socket 权限，便于非 root 的 ubuntu 用户与应用直接访问
sudo chmod 666 /var/run/docker.sock 2>/dev/null || true

if sudo docker info >/dev/null 2>&1; then
  echo "[start] Docker 就绪。"
else
  echo "[start] 警告：Docker 未就绪，代码执行功能将不可用（应用会优雅降级）。" >&2
fi
