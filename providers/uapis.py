# -*- coding: utf-8 -*-
"""UAPI 快递物流查询适配器（https://uapis.cn/docs/api-reference/get-misc-tracking-query）。
GET /api/v1/misc/tracking/query；认证可选（Authorization: Bearer <apiKey>），无 Key 走访客模式。"""
import json
import urllib.request
import urllib.parse
import urllib.error

from providers.errors import BizError

API = 'https://uapis.cn/api/v1/misc/tracking/query'

STATE_MAP = {
    'pending': 0,
    'picked_up': 1,
    'in_transit': 0,
    'out_for_delivery': 2,
    'delivered': 3,
    'exception': 4,
    'unknown': 0,
}


def is_configured(cfg):
    return True  # 访客模式可用


def query(params, cfg):
    qs = urllib.parse.urlencode({'tracking_number': params.get('number') or ''})
    if params.get('companyCode'):
        qs += '&carrier_code=' + urllib.parse.quote(str(params['companyCode']))
    if params.get('phone'):
        qs += '&phone=' + urllib.parse.quote(str(params['phone']))

    headers = {'User-Agent': 'logistics-tracker/1.0'}
    if cfg and cfg.get('apiKey'):
        headers['Authorization'] = 'Bearer ' + cfg['apiKey']

    req = urllib.request.Request(API + '?' + qs, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            status = resp.status
            body = resp.read().decode('utf-8')
    except urllib.error.HTTPError as e:
        status = e.code
        body = e.read().decode('utf-8', errors='replace')
    except urllib.error.URLError as e:
        raise BizError('请求 UAPI 失败：' + str(e.reason), 502)

    try:
        data = json.loads(body)
    except (ValueError, TypeError):
        raise BizError('UAPI 返回数据解析失败', 502)

    code = data.get('code')
    if code == 'NO_TRACKING_DATA' or status == 404:
        raise BizError('暂无物流信息，可尝试补充收件人手机尾号（4位）后重试', 400)
    if status == 429:
        raise BizError('调用频率超限或访客额度已用完，可到 uapis.cn 注册获取 API Key', 429)
    if code == 'INVALID_ARGUMENT' or status == 400:
        raise BizError(data.get('message') or '参数错误，请检查快递单号', 400)
    if status != 200:
        raise BizError(data.get('message') or ('查询失败（HTTP %s）' % status), status or 500)

    tracks = [
        {'time': t.get('time') or '', 'status': '', 'context': t.get('context') or '', 'area': ''}
        for t in (data.get('tracks') or [])
    ]
    state = STATE_MAP.get(data.get('status_code'), 0)

    return {
        'company': data.get('carrier_name') or params.get('company') or data.get('carrier_code') or '',
        'companyCode': data.get('carrier_code') or params.get('companyCode') or '',
        'number': data.get('tracking_number') or params.get('number'),
        'state': state,
        'stateText': data.get('status') or '',
        'traces': tracks,
        'provider': 'uapis',
        'isMock': False,
        'completedAt': data.get('completed_at') or '',
    }
