# -*- coding: utf-8 -*-
"""模拟数据 provider：未配置真实平台 Key 时兜底，保证流程可演示。
相同单号生成确定性结果。"""
import random
import time

from providers.companies import get_name

CITIES = ['杭州', '上海', '广州', '深圳', '北京', '武汉', '成都', '南京', '西安', '长沙']
SITE_NAMES = ['菜鸟驿站', '丰巢快递柜', '门卫室', '前台', '本人']
COURIERS = ['王师傅', '李师傅', '张师傅', '陈师傅', '刘师傅', '赵师傅']


def _hash(s):
    h = 5381
    for ch in str(s):
        h = ((h << 5) + h + ord(ch)) & 0xFFFFFFFF
    return h


def _fmt(ts):
    return time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(ts))


def query(params):
    number = params.get('number') or ''
    company = params.get('company') or ''
    company_code = params.get('companyCode') or ''

    seed = _hash(number)
    rng = random.Random(seed)
    name = get_name(company_code) or company or '快递'

    def pick(arr):
        return arr[rng.randrange(len(arr))]

    end_state = seed % 3  # 0 签收 / 1 派送中 / 2 运输中
    now = time.time()
    steps = 5 + rng.randrange(3)  # 5-7 条轨迹

    milestones = ['揽收']
    via_count = min(steps - 3, len(CITIES))
    for _ in range(via_count):
        milestones.append('转运:' + pick(CITIES))
    if end_state == 0:
        milestones.append('派送:' + pick(CITIES))
        milestones.append('签收')
    elif end_state == 1:
        milestones.append('派送:' + pick(CITIES))
    else:
        milestones.append('运输中')

    total_days = 2 + rng.randrange(3)
    start = now - total_days * 24 * 3600
    seg = total_days * 24 * 3600 / (len(milestones) - 1) if len(milestones) > 1 else 0
    times = []
    for i in range(len(milestones)):
        times.append(start + i * seg + rng.random() * 3600)
    if end_state != 0:
        times[-1] = now - rng.random() * 3600

    state, state_text = 0, '运输中'
    traces = []
    for i, m in enumerate(milestones):
        if m == '揽收':
            context = '%s已揽收快件，揽收员：%s' % (name, pick(COURIERS))
            status = '已揽收'
            state, state_text = 1, '已揽收'
        elif m.startswith('转运:'):
            context = '快件已到达【%s】转运中心' % m[3:]
            status = '运输中'
        elif m.startswith('派送:'):
            context = '快件已到达【%s】派送点，快递员%s正在派送' % (m[3:], pick(COURIERS))
            status = '派送中'
            state, state_text = 2, '派送中'
        elif m == '签收':
            context = '快件已签收，签收人：%s' % pick(SITE_NAMES)
            status = '已签收'
            state, state_text = 3, '已签收'
        else:
            context = '快件正在运输途中'
            status = '运输中'
        traces.append({'time': _fmt(times[i]), 'status': status, 'context': context, 'area': ''})

    if end_state == 2:
        state, state_text = 0, '在途'

    traces.reverse()

    return {
        'company': name,
        'companyCode': company_code,
        'number': number,
        'state': state,
        'stateText': state_text,
        'traces': traces,
        'provider': 'mock',
        'isMock': True,
    }
