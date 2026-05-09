"""插件注册中心 - 统一管理所有插件"""
from dataclasses import dataclass, fields, MISSING
from typing import Dict, List, Type, Callable, Optional
from functools import wraps


@dataclass
class PluginInfo:
    """插件元信息"""
    name: str
    software: str  # 'maya', 'ue', etc.
    plugin_class: Type
    config_class: Type
    description: str = ""


class PluginRegistry:
    """插件注册表"""
    _plugins: Dict[str, PluginInfo] = {}
    _software_plugins: Dict[str, List[str]] = {}  # software -> [plugin_names]
    
    @classmethod
    def register(cls, software: str, name: str, description: str = ""):
        """装饰器：注册插件"""
        def decorator(plugin_class):
            # 自动提取 config_class
            config_class = getattr(plugin_class, 'config_class', None)
            if config_class is None:
                # 如果没有定义 config_class，创建一个空的
                config_class = dataclass(type(f'{name}Config', (), {}))
            
            plugin_info = PluginInfo(
                name=name,
                software=software,
                plugin_class=plugin_class,
                config_class=config_class,
                description=description or plugin_class.__doc__ or ""
            )
            
            cls._plugins[name] = plugin_info
            
            # 按软件分类
            if software not in cls._software_plugins:
                cls._software_plugins[software] = []
            if name not in cls._software_plugins[software]:
                cls._software_plugins[software].append(name)
            
            return plugin_class
        return decorator
    
    @classmethod
    def get(cls, name: str) -> Optional[PluginInfo]:
        """获取插件信息"""
        return cls._plugins.get(name)
    
    @classmethod
    def list_by_software(cls, software: str) -> List[str]:
        """获取某软件的所有插件名"""
        return cls._software_plugins.get(software, [])
    
    @classmethod
    def all_plugins(cls) -> Dict[str, PluginInfo]:
        """获取所有插件"""
        return cls._plugins.copy()
    
    @classmethod
    def get_config_defaults(cls, name: str) -> Dict[str, any]:
        """获取插件配置的默认值"""
        plugin_info = cls.get(name)
        if not plugin_info:
            return {}
        
        defaults = {}
        for field in fields(plugin_info.config_class):
            if field.default is not MISSING:
                defaults[field.name] = field.default
            elif field.default_factory is not MISSING:
                defaults[field.name] = field.default_factory()
            else:
                defaults[field.name] = ""
        return defaults


# 便捷函数
register = PluginRegistry.register
get_plugin = PluginRegistry.get
list_plugins = PluginRegistry.list_by_software