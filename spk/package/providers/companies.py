# -*- coding: utf-8 -*-
"""快递公司编码表 + 单号前缀识别规则。"""
import re

COMPANIES = {
    'shunfeng': {'name': '顺丰速运', 'kdniao': 'SF', 'prefixes': [r'^SF\d{12,}', r'^SF\d+']},
    'yuantong': {'name': '圆通速递', 'kdniao': 'YTO', 'prefixes': [r'^YT\d+', r'^\d{10,13}$']},
    'zhongtong': {'name': '中通快递', 'kdniao': 'ZTO', 'prefixes': [r'^(75|78|68|731|751)\d+']},
    'shentong': {'name': '申通快递', 'kdniao': 'STO', 'prefixes': [r'^(77|268|368|468|968)\d+']},
    'yunda': {'name': '韵达快递', 'kdniao': 'YD', 'prefixes': [r'^(4|10|12|15|16|17|19)\d{12,}$']},
    'huitongkuaidi': {'name': '百世快递', 'kdniao': 'HTKY', 'prefixes': [r'^700\d+']},
    'ems': {'name': '邮政 EMS', 'kdniao': 'EMS', 'prefixes': [r'^(EA|EB|EK|EL|SA|SB)\d+CN$', r'^(EA|EB|EK|EL)\d+', r'^EMS\d+']},
    'jd': {'name': '京东物流', 'kdniao': 'JD', 'prefixes': [r'^JD\d+', r'^JDV\d+']},
    'jtexpress': {'name': '极兔速递', 'kdniao': 'JTSD', 'prefixes': [r'^JT\d+']},
    'debangkuaidi': {'name': '德邦快递', 'kdniao': 'DBL', 'prefixes': [r'^DPK\d+', r'^DP\d+']},
    'zhaijisong': {'name': '宅急送', 'kdniao': 'ZJS', 'prefixes': [r'^A\d+']},
    'youzhengguonei': {'name': '邮政国内包裹', 'kdniao': 'YZPY', 'prefixes': [r'^(PA|PH|PG)\d+']},
}


def identify(number):
    if not number:
        return None
    n = str(number).strip().upper()
    for code, c in COMPANIES.items():
        for p in c['prefixes']:
            if re.match(p, n):
                return {'code': code, 'name': c['name'], 'kdniao': c['kdniao']}
    return None


def get_name(code):
    return COMPANIES.get(code, {}).get('name', code or '')


def get_kdniao(code):
    return COMPANIES.get(code, {}).get('kdniao', '')


def list_companies():
    return [{'code': code, 'name': c['name']} for code, c in COMPANIES.items()]
