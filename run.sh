#!/usr/bin/env bash
set -euo pipefail

# 一键启动脚本（默认在项目根目录执行）
# 用法：bash run.sh

PROJECT_ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$PROJECT_ROOT"

echo "[1/4] 检查 Python..."
python3 --version

echo "[2/4] 安装依赖（若已安装会自动跳过）..."
python3 -m pip install -r requirements.txt

echo "[3/4] 检查 Ollama 服务（默认 http://localhost:11434）..."
if ! curl -sSf "http://localhost:11434/api/tags" >/dev/null; then
  echo "[ERROR] 未检测到 Ollama 服务，请先启动 Ollama。"
  echo "        例如：ollama serve"
  exit 1
fi

echo "[4/4] 启动评审流程..."
python3 pingwei.py

echo "[DONE] 评审流程已执行完成。"
