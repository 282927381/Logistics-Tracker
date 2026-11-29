# -*- coding: utf-8 -*-
"""订单历史存储：data/orders.json。"""
import os
import json
import time
import random
import string
from datetime import datetime, timezone

from config import DATA_DIR

DATA_FILE = os.path.join(DATA_DIR, 'orders.json')


def _ensure():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump([], f)


def _read_all():
    _ensure()
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            arr = json.load(f)
        return arr if isinstance(arr, list) else []
    except (OSError, ValueError):
        return []


def _write_all(orders):
    _ensure()
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(orders, f, ensure_ascii=False, indent=2)


def _gen_id():
    suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
    return 'o_' + str(int(time.time() * 1000)) + '_' + suffix


def _now_iso():
    return datetime.now(timezone.utc).isoformat(timespec='milliseconds').replace('+00:00', 'Z')


def upsert(order):
    orders = _read_all()
    idx = next((i for i, o in enumerate(orders) if o.get('number') == order.get('number')), -1)
    now = _now_iso()
    if idx >= 0:
        oid = orders[idx].get('id')
        created = orders[idx].get('createdAt', now)
    else:
        oid = _gen_id()
        created = now
    record = {
        'id': oid,
        'number': order.get('number'),
        'company': order.get('company') or '',
        'companyCode': order.get('companyCode') or '',
        'state': order.get('state', -1),
        'stateText': order.get('stateText') or '',
        'traces': order.get('traces') or [],
        'phone': order.get('phone') or '',
        'provider': order.get('provider') or 'mock',
        'isMock': bool(order.get('isMock')),
        'updatedAt': now,
        'createdAt': created,
    }
    if idx >= 0:
        orders[idx] = record
    else:
        orders.insert(0, record)
    _write_all(orders)
    return record


def list_orders(limit=50):
    return _read_all()[:limit]


def remove(order_id):
    orders = _read_all()
    next_orders = [o for o in orders if o.get('id') != order_id]
    _write_all(next_orders)
    return len(next_orders) != len(orders)


def clear():
    _write_all([])
