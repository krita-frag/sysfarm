"""运行时上下文 - 在子进程中提供执行环境"""
import json
import traceback
import sys
import os


class Runtime:
    """为插件提供运行时环境，包括状态上报、初始化等"""
    
    def __init__(self, addr: str, port: int):
        self.addr = addr
        self.port = port
        self.conn = None
        self._value = 0
        self.tasknum = 0
        self.filename = ""
        
    def _get_connection(self):
        """获取 HTTP 连接"""
        if self.conn is None:
            try:
                import http.client as httplib
            except ImportError:
                import httplib
            self.conn = httplib.HTTPConnection(self.addr, self.port)
        return self.conn
    
    def send_status(self, name: str, status: str, message: str = ""):
        """发送状态更新"""
        try:
            data = {"name": name, "status": status}
            if message:
                data["message"] = message
            self._send_request(json.dumps(data))
        except (OSError, ConnectionError):
            pass  # 状态发送失败不应中断任务
    
    def send_progress(self, current: int, total: int):
        """发送进度更新"""
        try:
            data = {
                "name": self.filename,
                "status": "LOADING",
                "tasknum": str(total),
                "taskid": str(current)
            }
            self._send_request(json.dumps(data))
        except (OSError, ConnectionError):
            pass
    
    def _send_request(self, request: str, path: str = "/task"):
        """发送 HTTP 请求"""
        conn = self._get_connection()
        encoded = request.encode('utf-8')
        headers = {
            'Content-type': 'application/json; charset=utf-8',
            'Content-Length': str(len(encoded))
        }
        conn.request("POST", path, encoded, headers)
        return conn.getresponse().read()
    
    def wrap(self, func):
        """装饰器：包装插件执行，提供错误处理和状态上报"""
        def wrapper(*args, **kwargs):
            self.send_status(self.filename, "LOADING", f"{self.filename} loading...")
            try:
                result = func(*args, **kwargs)
                self.send_status(self.filename, "SUCCEED")
                return result
            except Exception as e:
                error_format = traceback.format_exc().replace('\t', '\\t').replace('\n', '\\n').replace('\r', '\\r').replace('"', "'").replace('\\', '\\\\')
                self.send_status(self.filename, "ERROR", error_format)
                raise
        return wrapper
    
    def close(self):
        """关闭连接"""
        if self.conn:
            self.conn.close()


class MayaRuntime(Runtime):
    """Maya 专用运行时"""
    
    def __init__(self, addr: str, port: int, exclude_plugin_dirs: list = None):
        super().__init__(addr, port)
        self.exclude_plugin_dirs = exclude_plugin_dirs or []
        self._initialized = False
    
    def initialize(self):
        """初始化 Maya standalone"""
        if self._initialized:
            return
            
        # 移除指定插件路径
        if self.exclude_plugin_dirs:
            current_path = os.environ.get('MAYA_PLUG_IN_PATH', '')
            new_path = ';'.join([
                p for p in current_path.split(';') 
                if not any(p.startswith(excluded) for excluded in self.exclude_plugin_dirs)
            ])
            os.environ['MAYA_PLUG_IN_PATH'] = new_path
        
        # 初始化 Maya
        try:
            import maya.standalone
            maya.standalone.initialize(name="python")
            self._initialized = True
        except Exception:
            pass  # 可能已经在 Maya 环境中
    
    def uninitialize(self):
        """卸载 Maya standalone"""
        if not self._initialized:
            return
        try:
            import maya.standalone
            maya.standalone.uninitialize()
        except Exception:
            pass
    
    def wrap(self, func):
        """Maya 专用包装器，包含初始化和清理"""
        def wrapper(*args, **kwargs):
            self.initialize()
            try:
                return super(MayaRuntime, self).wrap(func)(*args, **kwargs)
            finally:
                self.uninitialize()
                self.close()
        return wrapper