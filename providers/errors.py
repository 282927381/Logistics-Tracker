# -*- coding: utf-8 -*-
"""业务错误：携带 HTTP 状态码，由 server 层据此返回 4xx/5xx。"""


class BizError(Exception):
    def __init__(self, msg, status_code=400):
        super().__init__(msg)
        self.status_code = status_code
