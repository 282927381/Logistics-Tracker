# -*- coding: utf-8 -*-
"""快递物流订单查询系统 —— Python 后端入口（仅标准库，零第三方依赖）。"""
import os
import json
import urllib.parse
import webbrowser
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from config import PORT, PUBLIC_DIR
from config_store import get_public_config, get_runtime_config, save_config, reset_config
import store
from providers import companies
from providers import query_logistics, get_active_provider
from providers.errors import BizError

MIME = {
    '.html': 'text/html; charset=utf-8',
    '.css': 'text/css; charset=utf-8',
    '.js': 'text/javascript; charset=utf-8',
    '.json': 'application/json; charset=utf-8',
    '.svg': 'image/svg+xml',
    '.png': 'image/png',
    '.ico': 'image/x-icon',
}


class Handler(BaseHTTPRequestHandler):
    server_version = 'LogisticsTracker/1.0'
    protocol_version = 'HTTP/1.1'

    # ---------- 基础响应 ----------
    def _respond(self, code, body_bytes, content_type):
        self.send_response(code)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET,POST,DELETE,OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, X-Admin-Password')
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(body_bytes)))
        self.end_headers()
        self.wfile.write(body_bytes)

    def _send_json(self, code, data):
        body = json.dumps(data, ensure_ascii=False).encode('utf-8')
        self._respond(code, body, 'application/json; charset=utf-8')

    def _read_body(self):
        try:
            length = int(self.headers.get('Content-Length', '0') or 0)
        except ValueError:
            length = 0
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        if not raw:
            return {}
        try:
            return json.loads(raw.decode('utf-8'))
        except (ValueError, UnicodeDecodeError):
            raise BizError('无效的请求体', 400)

    def _admin_authorized(self):
        pwd = get_runtime_config().get('adminPassword') or ''
        if not pwd:
            return True  # 未设置口令，免认证
        return self.headers.get('X-Admin-Password') == pwd

    def log_message(self, format, *args):
        pass  # 静默，避免刷屏

    # ---------- 路由 ----------
    def do_OPTIONS(self):
        self._respond(204, b'', 'text/plain')

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        pathname = urllib.parse.unquote(parsed.path)
        try:
            if pathname == '/api/companies':
                return self._send_json(200, {'data': companies.list_companies()})
            if pathname == '/api/orders':
                return self._send_json(200, {'data': store.list_orders()})
            if pathname == '/api/status':
                active = get_active_provider()
                return self._send_json(200, {'data': {'activeProvider': active, 'isMock': active == 'mock'}})

            if pathname.startswith('/api/admin/'):
                if not self._admin_authorized():
                    return self._send_json(401, {'error': '需要管理员口令', 'needAuth': True})
            if pathname == '/api/admin/config':
                pub = get_public_config()
                return self._send_json(200, {
                    'data': {**pub, 'activeProvider': get_active_provider(), 'orderCount': len(store.list_orders())}
                })

            return self._serve_static(pathname)
        except BizError as e:
            return self._send_json(e.status_code, {'error': str(e)})
        except Exception as e:
            return self._send_json(500, {'error': str(e) or '服务器内部错误'})

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        pathname = urllib.parse.unquote(parsed.path)
        try:
            if pathname.startswith('/api/admin/') and not self._admin_authorized():
                return self._send_json(401, {'error': '需要管理员口令', 'needAuth': True})

            if pathname == '/api/track':
                return self._handle_track()
            if pathname == '/api/orders/clear':
                store.clear()
                return self._send_json(200, {'ok': True, 'data': []})
            if pathname == '/api/admin/config':
                pub = save_config(self._read_body())
                return self._send_json(200, {'data': {**pub, 'activeProvider': get_active_provider()}})
            if pathname == '/api/admin/config/reset':
                pub = reset_config()
                return self._send_json(200, {'data': {**pub, 'activeProvider': get_active_provider()}})
            if pathname == '/api/admin/test':
                return self._handle_test()

            return self._send_json(404, {'error': '接口不存在'})
        except BizError as e:
            return self._send_json(e.status_code, {'error': str(e)})
        except Exception as e:
            return self._send_json(500, {'error': str(e) or '服务器内部错误'})

    def do_DELETE(self):
        parsed = urllib.parse.urlparse(self.path)
        pathname = urllib.parse.unquote(parsed.path)
        query = urllib.parse.parse_qs(parsed.query)
        if pathname == '/api/orders':
            oid = (query.get('id') or [''])[0]
            if not oid:
                return self._send_json(400, {'error': '缺少订单 id'})
            store.remove(oid)
            return self._send_json(200, {'ok': True, 'data': store.list_orders()})
        return self._send_json(404, {'error': '接口不存在'})

    # ---------- 业务处理 ----------
    def _query(self, number, company_code, company, phone):
        return query_logistics({
            'number': number,
            'company': company,
            'companyCode': company_code,
            'phone': phone or '',
        })

    def _handle_track(self):
        body = self._read_body()
        number = str(body.get('number') or '').strip()
        if not number:
            raise BizError('请输入快递单号', 400)
        identified = companies.identify(number)
        company_code = body.get('companyCode') or (identified['code'] if identified else '')
        company = body.get('company') or (identified['name'] if identified else companies.get_name(company_code))
        result = self._query(number, company_code, company, body.get('phone') or '')
        result['phone'] = body.get('phone') or ''
        record = store.upsert(result)
        return self._send_json(200, {'data': record})

    def _handle_test(self):
        body = self._read_body()
        number = str(body.get('number') or '').strip()
        if not number:
            raise BizError('请输入测试单号', 400)
        identified = companies.identify(number)
        company_code = body.get('companyCode') or (identified['code'] if identified else '')
        company = body.get('company') or (identified['name'] if identified else companies.get_name(company_code))
        result = self._query(number, company_code, company, '')
        return self._send_json(200, {'data': result})

    # ---------- 静态资源 ----------
    def _read_static(self, rel):
        full = os.path.normpath(os.path.join(PUBLIC_DIR, rel))
        if not full.startswith(PUBLIC_DIR):
            return None
        try:
            with open(full, 'rb') as f:
                return f.read()
        except OSError:
            return None

    def _serve_static(self, pathname):
        rel = ('index.html' if pathname == '/' else pathname).lstrip('/')
        rel = rel.replace('\\', '/')
        if '..' in rel.split('/'):
            return self._send_json(403, {'error': '禁止访问'})
        data = self._read_static(rel)
        ext = os.path.splitext(rel)[1].lower()
        if data is None and not ext:
            data = self._read_static('index.html')
            ext = '.html'
        if data is None:
            return self._send_json(404, {'error': '资源不存在'})
        self._respond(200, data, MIME.get(ext, 'application/octet-stream'))


def main():
    server = ThreadingHTTPServer(('0.0.0.0', PORT), Handler)
    print('物流查询系统已启动：http://localhost:%d' % PORT)
    print('后台管理：http://localhost:%d/admin.html' % PORT)
    active = get_active_provider()
    if active == 'mock':
        print('未配置物流平台 Key，当前使用模拟数据（mock）演示。')
    else:
        print('已配置「%s」，将使用真实查询。' % active)

    # 启动后自动打开浏览器（设置环境变量 AUTO_OPEN=0 可关闭，适合无图形界面的服务器）
    if os.environ.get('AUTO_OPEN', '1') not in ('0', 'false', 'False'):
        threading.Timer(1.0, lambda: webbrowser.open('http://localhost:%d' % PORT)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\n已停止。')


if __name__ == '__main__':
    main()
