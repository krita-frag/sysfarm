"""Playblast 插件"""
from dataclasses import dataclass
from core.plugin_registry import register


@dataclass
class PlayblastConfig:
    """Playblast 配置"""
    start_frame: int = 1
    end_frame: int = 100
    output_path: str = ""
    width: int = 1920
    height: int = 1080
    format: str = "qt"  # avi, qt, image
    compression: str = "H.264"
    percent: int = 100
    show_ornaments: bool = True


@register("maya", "playblast", "Create playblast from current scene")
class Playblast:
    """Playblast 插件"""
    config_class = PlayblastConfig
    
    def run(self, filename: str, config: PlayblastConfig):
        """执行 playblast"""
        import maya.cmds as cmds
        
        output = config.output_path or filename.replace('.ma', '.mov').replace('.mb', '.mov')
        
        cmds.playblast(
            startTime=config.start_frame,
            endTime=config.end_frame,
            filename=output,
            format=config.format,
            compression=config.compression,
            widthHeight=(config.width, config.height),
            percent=config.percent,
            showOrnaments=config.show_ornaments,
            forceOverwrite=True
        )