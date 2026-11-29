#!/usr/bin/env bash
# 为 spk 签名（需在 Linux 环境或群晖 NAS 上执行，使用 Synology 官方 synosign 工具）
# 用法: ./sign.sh [spk文件]
set -e

SPK="${1:-logistics-tracker.spk}"

if [ ! -f "$SPK" ]; then
  echo "错误：找不到 $SPK"
  exit 1
fi

# 1) 下载 synology-signature-tool（synosign）
if [ ! -x "./synosign" ]; then
  echo ">>> 下载 synology-signature-tool ..."
  wget -q "https://sourceforge.net/projects/synology-toolchain/files/SDK/DSM7.2/synology-signature-tool-v2.3.0.tar.gz"
  tar -xzf synology-signature-tool-v2.3.0.tar.gz
  echo ">>> synosign 已就绪"
fi

# 2) 生成密钥对（首次需要；后续复用 ./keys/）
if [ ! -f "./keys/private.key" ] || [ ! -f "./keys/cert.pem" ]; then
  echo ">>> 生成签名密钥对 ..."
  mkdir -p keys
  # synosign 生成密钥（具体参数以工具 --help 为准）
  ./synosign --generate-key --private-key ./keys/private.key --public-key ./keys/cert.pem
fi

# 3) 签名 spk
echo ">>> 签名 $SPK ..."
./synosign --key ./keys/private.key --cert ./keys/cert.pem --spk "$SPK"
echo ">>> 签名完成：$SPK（已写入 syno_signature.asc）"
