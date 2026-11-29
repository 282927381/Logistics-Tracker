# -*- coding: utf-8 -*-
"""快递鸟 即时查询适配器（需 EBusinessID + AppKey）。"""
import hashlib
import base64
import json
import urllib.request
import urllib.parse
import urllib.error

from providers.errors import BizError
from providers.companies import get_name, get_kdniao

API = 'https://api.kdniao.com/Ebusiness/EbusinessOrderHandle.aspx'

STATE_MAP = {0: 0, 1: 1, 2: 0, 3: 3, 4: 4}
STATE_TEXT = {0: '在途', 1: '已揽收', 2: '派送中', 3: '已签收', 4: '疑难件', 5: '退件'}


def is_configured(cfg):
    return bool(cfg and cfg.get('eBusinessId') and cfg.get('appKey'))


def query(params, cfg):
    if not is_configured(cfg):
        raise BizError('快递鸟未配置', 400)

    request_data = json.dumps({
        'LogisticCode': params.get('number'),
        'ShipperCode': params.get('kdniaoCode') or get_kdniao(params.get('companyCode') or '') or '',
    }, ensure_ascii=False)
    data_sign = base64.b64encode(
        hashlib.md5((request_data + cfg['appKey']).encode('utf-8')).hexdigest().encode('utf-8')
    ).decode('utf-8')

    form = urllib.parse.urlencode({
        'RequestData': request_data,
        'EBusinessID': cfg['eBusinessId'],
        'RequestType': '1002',
        'DataSign': data_sign,
        'DataType': '2',
    }).encode('utf-8')

    req = urllib.request.Request(API, data=form, headers={'Content-Type': 'application/x-www-form-urlencoded'})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            body = resp.read().decode('utf-8')
    except urllib.error.URLError as e:
        raise BizError('请求快递鸟失败：' + str(e.reason), 502)

    try:
        data = json.loads(body)
    except ValueError:
        raise BizError('快递鸟返回数据解析失败', 502)

    if data.get('Success') in (False, 'false'):
        raise BizError(data.get('Reason') or '查询失败，请确认单号与快递公司是否匹配', 400)

    traces = [
        {
            'time': t.get('AcceptTime') or '',
            'status': t.get('Action') or '',
            'context': t.get('AcceptStation') or '',
            'area': t.get('Location') or '',
        }
        for t in (data.get('Traces') or [])
    ]
    traces.reverse()  # 快递鸟为正序，倒序（最新在前）

    state = STATE_MAP.get(data.get('State'), 0)

    return {
        'company': data.get('ShipperCode') or params.get('company') or get_name(params.get('companyCode')),
        'companyCode': params.get('companyCode'),
        'number': params.get('number'),
        'state': state,
        'stateText': STATE_TEXT.get(state, '在途'),
        'traces': traces,
        'provider': 'kdniao',
        'isMock': False,
    }
