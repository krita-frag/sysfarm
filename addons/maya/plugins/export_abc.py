"""ABC 导出插件"""
from dataclasses import dataclass
from core.plugin_registry import register


@dataclass
class ExportABCConfig:
    """ABC 导出配置"""
    start_frame: int = 1
    end_frame: int = 100
    output_path: str = ""
    uv_write: bool = True
    write_visibility: bool = True


@register("maya", "export_abc", "Export selected objects to Alembic format")
class ExportABC:
    """ABC 导出插件"""
    config_class = ExportABCConfig
    
    def run(self, filename: str, config: ExportABCConfig):
        """执行导出"""
        import maya.cmds as cmds
        
        # 加载插件
        if not cmds.pluginInfo('AbcExport', query=True, loaded=True):
            cmds.loadPlugin('AbcExport')
        
        # 构建导出命令
        export_cmd = f'''
        -frameRange {config.start_frame} {config.end_frame}
        -uvWrite {"on" if config.uv_write else "off"}
        -writeVisibility {"on" if config.write_visibility else "off"}
        -root |world
        -file "{config.output_path or filename}"
        '''
        
        cmds.AbcExport(j=export_cmd.strip())