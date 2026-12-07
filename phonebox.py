import argparse, ctypes, json, shutil, secrets, hmac
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
class Memory(ctypes.Structure):
    _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(n,ctypes.c_ulonglong) for n in ('total','available','page','freepage','virtual','freevirtual','extended')]
p=argparse.ArgumentParser(); p.add_argument('--bind',default='127.0.0.1'); p.add_argument('--port',type=int,default=8765); a=p.parse_args(); token=secrets.token_urlsafe(24)
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def do_GET(self):
        q=urlparse(self.path)
        if not hmac.compare_digest(parse_qs(q.query).get('key',[''])[0],token): self.send_error(403); return
        if q.path!='/': self.send_error(404); return
        m=Memory(); m.length=ctypes.sizeof(m)
        if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)): self.send_error(500); return
        disk=shutil.disk_usage('C:/'); body=f'<html><meta name="viewport" content="width=device-width"><meta http-equiv="refresh" content="3"><title>NexTech PhoneBox</title><body style="background:#101827;color:#55e3ff;font:24px Arial;padding:24px"><h1>PhoneBox</h1><p>RAM: {m.load}%</p><p>Disk C: {100*disk.used/disk.total:.1f}%</p></body></html>'.encode()
        self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(body)
print(f'Open http://{a.bind}:{a.port}/?key={token}'); ThreadingHTTPServer((a.bind,a.port),Handler).serve_forever()
