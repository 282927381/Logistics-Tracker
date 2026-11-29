# -*- coding: utf-8 -*-
"""Provider 注册与统一分发。
顺序：默认平台优先 → 其余真实平台 →（uapis 免费兜底，始终可用）→ mock。"""
from . import uapis, kuaidi100, kdniao, mock
from .errors import BizError
from config_store import get_runtime_config

REGISTRY = {
    'kuaidi100': kuaidi100,
    'kdniao': kdniao,
    'uapis': uapis,
}


def _build_order(config):
    order = []
    default = config['defaultProvider']
    if default in REGISTRY:
        order.append(default)
    for name in REGISTRY:
        if name != default:
            order.append(name)
    return order


def query_logistics(params):
    config = get_runtime_config()
    if config['defaultProvider'] == 'mock':
        return mock.query(params)
    for name in _build_order(config):
        p = REGISTRY[name]
        if not p.is_configured(config['providers'].get(name, {})):
            continue
        # 已配置：真实查询，报错直接抛出
        return p.query(params, config['providers'].get(name, {}))
    return mock.query(params)


def get_active_provider():
    config = get_runtime_config()
    if config['defaultProvider'] == 'mock':
        return 'mock'
    for name in _build_order(config):
        if REGISTRY[name].is_configured(config['providers'].get(name, {})):
            return name
    return 'mock'


__all__ = ['query_logistics', 'get_active_provider', 'BizError', 'REGISTRY']
