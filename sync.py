#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Aimi 英语 · 极简存档同步服务（纯标准库，无第三方依赖）

    GET  /state/<名字>?p=<口令>   读取存档
    POST /state/<名字>            覆盖写入，body = {"pass": 口令, "updatedAt": 时间戳, "state": {...}}
    GET  /health                  健康检查

存档身份 = 名字 + 口令，文件名 = sha1(名字 + \\x1f + 口令) 的前 16 位。
所以同名不同口令就是两份互不相干的记录（别人家孩子也叫 Aimi 也不会串），
中文/emoji 名字也不会变成奇怪的路径；名字限定 1~10 个中英文、数字、下划线，口令 4~8 位。
有口令但不落盘：文件名是哈希，存档内容里只写名字，不记口令。
单个存档上限 256 KB，够存几百个单词的学习记录。

设计取向：绝不因为云端坏了影响孩子玩——前端所有同步请求失败都静默忽略。
"""
import hashlib
import json
import os
import re
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler

try:                                   # Python 3.7+ 自带线程版
    from http.server import ThreadingHTTPServer
except ImportError:                    # 老系统（如 CentOS 7 的 python 3.6）兜底
    import socketserver
    from http.server import HTTPServer

    class ThreadingHTTPServer(socketserver.ThreadingMixIn, HTTPServer):
        daemon_threads = True

DATA = os.environ.get("AIMI_DATA") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
PORT = int(os.environ.get("AIMI_PORT", "8903"))
NAME_RE = re.compile(r"^[\w\u4e00-\u9fa5·\-]{1,10}$")
PASS_RE = re.compile(r"^.{4,8}$")
MAX_BODY = 256 * 1024
LOCK = threading.Lock()


def path_for(name, password):
    h = hashlib.sha1((name + "\x1f" + password).encode("utf-8")).hexdigest()[:16]
    return os.path.join(DATA, h + ".json")


class Handler(BaseHTTPRequestHandler):
    server_version = "aimi-sync/1.0"
    protocol_version = "HTTP/1.1"

    # ---------- 工具 ----------
    def _json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET,POST,OPTIONS")
        self.end_headers()
        self.wfile.write(body)

    def _name(self):
        m = re.match(r"^/state/([^/]+)/?$", self.path.split("?")[0])
        if not m:
            return None
        name = urllib.parse.unquote(m.group(1))
        return name if NAME_RE.match(name) else None

    def log_message(self, fmt, *args):
        pass

    # ---------- 路由 ----------
    def do_OPTIONS(self):
        self._json(200, {"ok": True})

    def do_GET(self):
        if self.path.split("?")[0].rstrip("/") in ("/health", ""):
            return self._json(200, {"ok": True})
        name = self._name()
        if not name:
            return self._json(404, {"ok": False, "err": "name?"})
        qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        password = (qs.get("p") or [""])[0]
        if not PASS_RE.match(password):
            return self._json(401, {"ok": False, "err": "pass?"})
        p = path_for(name, password)
        with LOCK:
            try:
                with open(p, "r", encoding="utf-8") as f:
                    d = json.load(f)
            except (IOError, ValueError):
                d = {"name": name, "updatedAt": 0, "state": None}
        return self._json(200, d)

    def do_POST(self):
        name = self._name()
        if not name:
            return self._json(404, {"ok": False, "err": "name?"})
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = 0
        if n <= 0 or n > MAX_BODY:
            return self._json(413, {"ok": False, "err": "body size"})
        try:
            body = json.loads(self.rfile.read(n).decode("utf-8"))
            state = body.get("state")
            updated = int(body.get("updatedAt") or 0)
            password = str(body.get("pass") or "")
            if not isinstance(state, dict):
                raise ValueError("state")
            if not PASS_RE.match(password):
                return self._json(401, {"ok": False, "err": "pass?"})
        except (ValueError, UnicodeDecodeError):
            return self._json(400, {"ok": False, "err": "bad json"})
        rec = {"name": name, "updatedAt": updated, "state": state}
        os.makedirs(DATA, exist_ok=True)
        target = path_for(name, password)
        tmp = target + ".tmp"
        with LOCK:
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(rec, f, ensure_ascii=False, separators=(",", ":"))
            os.replace(tmp, target)
        return self._json(200, {"ok": True, "updatedAt": updated})


if __name__ == "__main__":
    os.makedirs(DATA, exist_ok=True)
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print("aimi sync listening on 127.0.0.1:%d, data=%s" % (PORT, DATA), flush=True)
    srv.serve_forever()