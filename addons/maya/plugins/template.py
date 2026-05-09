"""模板插件示例"""
from dataclasses import dataclass
from core.plugin_registry import register


@dataclass
class TemplateConfig:
    """模板配置"""
    parm1: str = "tsts"  # 参数1
    parm2: int = 2  # 参数2


@register("maya", "template", "Template plugin example")
class Template:
    """模板插件"""
    config_class = TemplateConfig

    def run(self, filename: str, config: TemplateConfig):
        """执行模板操作"""
        import maya.OpenMaya as om

        # 示例：创建 MIntArray
        int_array = om.MIntArray()
        int_array.append(42)

        print(config.parm1)
