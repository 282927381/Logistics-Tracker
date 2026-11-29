# -*- coding: utf-8 -*-
"""默认配置：端口、默认平台、各平台配置结构。
真实值由 config_store 从环境变量 / data/config.json 合并。"""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PUBLIC_DIR = os.path.join(BASE_DIR, 'public')
# 数据目录：优先环境变量（DSM 套件下指向可写的 PKGVAR），否则项目 data/
DATA_DIR = os.environ.get('LOGISTICS_DATA_DIR') or os.path.join(BASE_DIR, 'data')

PORT = int(os.environ.get('PORT', '3000'))
DEFAULT_PROVIDER = 'uapis'

# 各平台配置字段（默认值为空字符串）
PROVIDER_KEYS = {
    'kuaidi100': ['customer', 'key'],
    'kdniao': ['eBusinessId', 'appKey'],
    'uapis': ['apiKey'],
}
