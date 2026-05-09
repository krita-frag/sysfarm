"""运行器基类"""
import subprocess
import json
from abc import ABC, abstractmethod
from typing import Dict, Any


class BaseRunner(ABC):
    """软件运行器基类"""

    name = ""
    software_type = ""

    def __init__(self, software_path: str, executable_path: str, listen_addr: str, listen_port: int):
        self.software_path = software_path
        self.executable_path = executable_path
        self.listen_addr = listen_addr
        self.listen_port = listen_port

    @classmethod
    def load_plugins(cls):
        """加载该软件对应的插件（子类可覆盖）"""
        pass

    @abstractmethod
    def build_command(self, plugin_module: str, plugin_class: str,
                      filename: str, config: Dict[str, Any]) -> list:
        """构建执行命令"""
        pass

    def run(self, plugin_module: str, plugin_class: str,
            filename: str, config: Dict[str, Any]) -> subprocess.CompletedProcess:
        """执行插件"""
        cmd = self.build_command(plugin_module, plugin_class, filename, config)
        return subprocess.run(cmd, capture_output=True, text=True)

    def _escape_string(self, s: str) -> str:
        """转义字符串用于命令行"""
        return s.replace('"', '\\"').replace("'", "\\'")
