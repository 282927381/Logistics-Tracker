# -*- coding: utf-8 -*-
"""快递100 实时查询适配器（需 customer + key）。"""
import hashlib
import json
import urllib.request
import urllib.parse
import urllib.error

from providers.errors import BizError
from providers.companies import get_name

API = 'https://poll.kuaidi100.com/poll/query.do'

STATE_MAP = {'0': 0, '1': 1, '2': 4, '3': 3, '4': 5, '5': 2, '6': 5}
STATE_TEXT = {0: '在途', 1: '已揽收', 2: '派送中', 3: '已签收', 4: '疑难件', 5: '退件'}


def is_configured(cfg):
    return bool(cfg and cfg.get('customer') and cfg.get('key'))


def query(params, cfg):
    if not is_configured(cfg):
        raise BizError('快递100未配置', 400)

    param = json.dumps({
        'com': params.get('companyCode') or '',
        'num': params.get('number'),
        'phone': params.get('phone') or '',
        'resultv2': '1',
        'order': 'desc',
    }, ensure_ascii=False)
    sign = hashlib.md5((param + cfg['key'] + cfg['customer']).encode('utf-8')).hexdigest().upper()
    form = urllib.parse.urlencode({
        'customer': cfg['customer'],
        'sign': sign,
        'param': param,
    }).encode('utf-8')

    req = urllib.request.Request(API, data=form, headers={'Content-Type': 'application/x-www-form-urlencoded'})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            body = resp.read().decode('utf-8')
    except urllib.error.URLError as e:
        raise BizError('请求快递100失败：' + str(e.reason), 502)

    try:
        data = json.loads(body)
    except ValueError:
        raise BizError('快递100返回数据解析失败', 502)

    code = str(data.get('status', data.get('returnCode')))
    if code != '200':
        raise BizError(data.get('message') or data.get('msg') or '查询失败，请确认单号与快递公司是否匹配', 400)

    traces = [
        {
            'time': d.get('time') or d.get('ftime') or '',
            'status': d.get('status') or '',
            'context': d.get('context') or '',
            'area': ' '.join([x for x in [d.get('areaName') or '', d.get('location') or ''] if x]),
        }
        for d in (data.get('data') or [])
    ]
    state = STATE_MAP.get(str(data.get('state')), 0)

    return {
        'company': params.get('company') or get_name(params.get('companyCode')),
        'companyCode': params.get('companyCode'),
        'number': params.get('number'),
        'state': state,
        'stateText': STATE_TEXT.get(state, '在途'),
        'traces': traces,
        'provider': 'kuaidi100',
        'isMock': False,
    }
