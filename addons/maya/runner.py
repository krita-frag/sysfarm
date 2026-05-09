"""Maya 运行器"""
import os
import sys
import json
import platform
from core.base_runner import BaseRunner


class MayaRunner(BaseRunner):
    """Maya 专用运行器"""

    name = "Maya"
    software_type = "maya"

    def __init__(self, software_path: str = None, executable_path: str = None,
                 listen_addr: str = None, listen_port: int = None, project_root: str = None):
        # 如果没有提供路径，自动检测
        if software_path is None:
            software_path = self._detect_software_path()
        if executable_path is None:
            executable_path = self._detect_executable_path()

        super().__init__(software_path, executable_path, listen_addr or "127.0.0.1", listen_port or 7788)
        self.project_root = project_root or os.getcwd()
        self.exclude_plugin_dirs = ["//storageserver/Plugins/YlovePlugins/MayaPlugins/"]

    @classmethod
    def load_plugins(cls):
        """加载 Maya 插件"""
        from addons.maya.plugins import load_plugins
        load_plugins()

    @classmethod
    def _detect_executable_path(cls) -> str:
        """检测 mayapy 可执行文件"""
        if platform.system() == "Windows":
            return "mayapy.exe"
        else:
            return "mayapy"

    @classmethod
    def _detect_software_path(cls) -> str:
        """检测 Maya 安装路径"""
        if platform.system() == "Windows":
            try:
                import win32api
                import win32con
                key = win32api.RegOpenKey(
                    win32con.HKEY_CLASSES_ROOT,
                    r'MayaAsciiFile\DefaultIcon',
                    0,
                    win32con.KEY_READ
                )
                path = win32api.RegQueryValue(key, '').split(",")[0]
                win32api.RegCloseKey(key)
                return path.replace("\"", "")
            except (OSError, ImportError):
                return ""
        else:
            # macOS/Linux: 尝试从环境变量获取
            maya_path = os.environ.get('MAYA_LOCATION', '')
            if maya_path:
                return os.path.join(maya_path, 'bin', 'maya')
            return ""

    def build_command(self, plugin_module: str, plugin_class: str,
                      filename: str, config: dict) -> list:
        """构建 Maya Python 命令"""

        # 构建在子进程中执行的 Python 代码
        python_code = self._build_python_code(plugin_module, plugin_class, filename, config)

        # 获取 mayapy 路径
        mayapy_path = os.path.join(
            os.path.split(self.software_path)[0],
            self.executable_path
        )

        return [mayapy_path, "-c", python_code]

    def _build_python_code(self, plugin_module: str, plugin_class: str,
                           filename: str, config: dict) -> str:
        """构建在 mayapy 中执行的 Python 代码"""

        config_json = json.dumps(config)

        code = f'''
import sys
sys.path.insert(0, r"{self.project_root}")

from core.runtime import MayaRuntime
from {plugin_module} import {plugin_class}

runtime = MayaRuntime("{self.listen_addr}", {self.listen_port})
runtime.filename = r"{filename}"
runtime.exclude_plugin_dirs = {self.exclude_plugin_dirs}

@runtime.wrap
def main():
    plugin = {plugin_class}()
    config = {plugin_class}.config_class(**{config_json})
    plugin.run(r"{filename}", config)

main()
'''
        return code

    def run_batch(self, plugin_module: str, plugin_class: str,
                  filenames: list, config: dict) -> None:
        """批量执行"""
        for filename in filenames:
            self.run(plugin_module, plugin_class, filename, config)
