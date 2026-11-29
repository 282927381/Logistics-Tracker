#!/usr/bin/env bash
# 快递物流查询系统 —— Linux/macOS 启动脚本
cd "$(dirname "$0")"

if command -v python3 >/dev/null 2>&1; then
    exec python3 server.py
elif command -v python >/dev/null 2>&1; then
    exec python server.py
else
    echo "[ERROR] Python not found. Please install Python 3."
    exit 1
fi
