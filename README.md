# SysFarm

轻量批量任务执行工具

## 功能特性

- **多软件支持**：通过插件架构轻松扩展支持其他软件
- **插件系统**：基于配置 dataclass 的参数管理，插件注册与发现机制
- **实时监控**：HTTP 服务器实时接收并显示任务执行状态
- **可视化界面**：PyQt5 构建的图形界面，支持折叠参数面板

## 快速开始

```bash
# 安装依赖
pip install -e .

# 运行程序
python -m sysfarm
```

## 添加新软件支持

1. 创建 `addons/<software>/runner.py`，继承 `BaseRunner`
2. 实现 `build_command` 方法
3. 可选覆盖 `load_plugins` 方法加载软件专属插件

```python
from core.base_runner import BaseRunner

class UnrealRunner(BaseRunner):
    name = "Unreal"
    software_type = "unreal"

    @classmethod
    def load_plugins(cls):
        from addons.unreal.plugins import load_plugins
        load_plugins()

    def build_command(self, plugin_module, plugin_class, filename, config):
        # 实现命令构建
        pass
```
