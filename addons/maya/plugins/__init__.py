"""Maya 插件模块"""
import os
import importlib
from core.plugin_registry import PluginRegistry


def load_plugins():
    """自动加载所有 Maya 插件"""
    plugins_dir = os.path.dirname(__file__)
    
    for filename in os.listdir(plugins_dir):
        if filename.endswith('.py') and not filename.startswith('_'):
            module_name = filename[:-3]
            try:
                importlib.import_module(f'addons.maya.plugins.{module_name}')
            except Exception as e:
                print(f"Failed to load plugin {module_name}: {e}")


# 自动加载
load_plugins()