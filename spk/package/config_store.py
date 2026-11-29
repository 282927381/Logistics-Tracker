# -*- coding: utf-8 -*-
"""运行时配置存储：持久化到 data/config.json，供后台管理页读写。
合并优先级：环境变量 > data/config.json > 默认值。Key 脱敏为 hasKey 布尔，永不返回明文。"""
import os
import json

from config import DATA_DIR, DEFAULT_PROVIDER, PROVIDER_KEYS

CONFIG_FILE = os.path.join(DATA_DIR, 'config.json')

ENV_MAP = {
    'kuaidi100': {'customer': 'KUAIDI100_CUSTOMER', 'key': 'KUAIDI100_KEY'},
    'kdniao': {'eBusinessId': 'KDNIAO_EBUSINESS_ID', 'appKey': 'KDNIAO_APP_KEY'},
    'uapis': {'apiKey': 'UAPIS_API_KEY'},
}
SECRET_KEYS = {'key', 'appKey', 'apiKey'}
VALID_PROVIDERS = ['kuaidi100', 'kdniao', 'uapis', 'mock']


def _read_file():
    try:
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _write_file(cfg):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)


def get_runtime_config():
    file_cfg = _read_file()
    providers = {}
    for name, keys in PROVIDER_KEYS.items():
        file_prov = (file_cfg.get('providers') or {}).get(name) or {}
        merged = {}
        for key in keys:
            env_key = (ENV_MAP.get(name) or {}).get(key, '')
            env_val = os.environ.get(env_key, '') if env_key else ''
            merged[key] = env_val or file_prov.get(key) or ''
        providers[name] = merged
    default_provider = os.environ.get('LOGISTICS_PROVIDER') or file_cfg.get('defaultProvider') or DEFAULT_PROVIDER
    admin_password = os.environ.get('ADMIN_PASSWORD') or file_cfg.get('adminPassword') or ''
    return {'defaultProvider': default_provider, 'providers': providers, 'adminPassword': admin_password}


def get_public_config():
    rt = get_runtime_config()
    providers = {}
    for name, cfg in rt['providers'].items():
        pub = {}
        for k, v in cfg.items():
            if k in SECRET_KEYS:
                pub[k] = ''
                pub['hasKey'] = bool(v)
            else:
                pub[k] = v or ''
        providers[name] = pub
    return {
        'defaultProvider': rt['defaultProvider'],
        'providers': providers,
        'hasPassword': bool(rt['adminPassword']),
    }


def save_config(input_data):
    file_cfg = _read_file()
    next_cfg = dict(file_cfg)

    if input_data and input_data.get('defaultProvider') in VALID_PROVIDERS:
        next_cfg['defaultProvider'] = input_data['defaultProvider']

    if input_data and input_data.get('providers'):
        next_cfg.setdefault('providers', {})
        for name, cfg in input_data['providers'].items():
            if name not in PROVIDER_KEYS:
                continue
            next_cfg['providers'].setdefault(name, {})
            for k, raw in (cfg or {}).items():
                val = str(raw or '').strip()
                if k in SECRET_KEYS:
                    if val == '':
                        continue  # 留空保留旧值
                    next_cfg['providers'][name][k] = val
                else:
                    next_cfg['providers'][name][k] = val

    if input_data and 'adminPassword' in input_data:
        val = str(input_data.get('adminPassword') or '').strip()
        if val != '':
            next_cfg['adminPassword'] = val

    _write_file(next_cfg)
    return get_public_config()


def reset_config():
    _write_file({})
    return get_public_config()
