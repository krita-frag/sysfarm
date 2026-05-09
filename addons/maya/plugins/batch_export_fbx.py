"""批量 FBX 导出插件"""
from dataclasses import dataclass
from core.plugin_registry import register


@dataclass
class BatchExportFBXConfig:
    """批量 FBX 导出配置"""
    output_path: str = ""
    export_animation: bool = False
    bake_animation: bool = True
    export_constraints: bool = False


@register("maya", "batch_export_fbx", "Batch export objects to FBX format")
class BatchExportFBX:
    """批量 FBX 导出插件"""
    config_class = BatchExportFBXConfig
    
    def run(self, filename: str, config: BatchExportFBXConfig):
        """执行导出"""
        import maya.cmds as cmds
        import maya.mel as mel
        
        # 加载 FBX 插件
        if not cmds.pluginInfo('fbxmaya', query=True, loaded=True):
            cmds.loadPlugin('fbxmaya')
        
        # 设置 FBX 导出选项
        mel.eval('FBXExportSmoothingGroups -v true;')
        mel.eval('FBXExportHardEdges -v false;')
        mel.eval('FBXExportTangents -v false;')
        mel.eval(f'FBXExportAnimation -v {"true" if config.export_animation else "false"};')
        mel.eval(f'FBXExportBakeComplexAnimation -v {"true" if config.bake_animation else "false"};')
        mel.eval(f'FBXExportConstraints -v {"true" if config.export_constraints else "false"};')
        
        # 导出
        output = config.output_path or filename.replace('.ma', '.fbx').replace('.mb', '.fbx')
        mel.eval(f'FBXExport -f "{output}" -s;')