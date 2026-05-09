import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from PyQt5.QtCore import QThread, pyqtSignal


class ListenServer(QThread):
    taskMessage = pyqtSignal(dict)
    poolMessage = pyqtSignal(dict)

    def __init__(self, port=7788):
        super().__init__()
        self.port = port
        self._stop_event = threading.Event()

    def run(self):
        task_signal = self.taskMessage
        pool_signal = self.poolMessage

        class RequestHandler(BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path == '/':
                    self.send_response(200)
                    self.send_header('Content-type', 'text/plain')
                    self.end_headers()
                    self.wfile.write(b'Hello SysFarm!')
                else:
                    self.send_response(404)
                    self.end_headers()

            def do_POST(self):
                content_length = int(self.headers.get('Content-Length', 0))
                body = self.rfile.read(content_length)
                try:
                    data = json.loads(body.decode('utf-8'))
                except (json.JSONDecodeError, UnicodeDecodeError):
                    self.send_response(400)
                    self.end_headers()
                    return

                if self.path == '/task':
                    if task_signal:
                        task_signal.emit(data)
                    response = data.get("message", "")
                    self.send_response(200)
                    self.send_header('Content-type', 'text/plain')
                    self.end_headers()
                    self.wfile.write(response.encode('utf-8'))
                elif self.path == '/pool':
                    if pool_signal:
                        pool_signal.emit(data)
                    self.send_response(200)
                    self.send_header('Content-type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps(data).encode('utf-8'))
                else:
                    self.send_response(404)
                    self.end_headers()

            def log_message(self, format, *args):
                pass

        self.server = HTTPServer(('0.0.0.0', self.port), RequestHandler)
        self.server.timeout = 1
        while not self._stop_event.is_set():
            self.server.handle_request()
        self.server.server_close()

    def stop(self):
        self._stop_event.set()