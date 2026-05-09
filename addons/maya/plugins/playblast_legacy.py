"""Playblast 插件（旧版兼容）"""
from dataclasses import dataclass
from core.plugin_registry import register


@dataclass
class PlayblastLegacyConfig:
    """Playblast 配置"""
    pass  # 无额外参数


@register("maya", "playblast_legacy", "Create playblast video (legacy)")
class PlayblastLegacy:
    """Playblast 插件（旧版兼容）"""
    config_class = PlayblastLegacyConfig

    def run(self, filename: str, config: PlayblastLegacyConfig):
        """执行 playblast"""
        import os
        import maya.cmds as cmds

        # 打开文件
        cmds.file(filename, o=1, f=1)

        # 加载插件
        try:
            cmds.loadPlugin("animImportExport")
        except RuntimeError:
            pass

        # 设置输出路径
        videos_path = os.path.dirname(filename)
        videos_name = os.path.splitext(os.path.basename(filename))[0]
        mov_path = os.path.join(videos_path, f"{videos_name}.mov")

        # 查找相机
        your_cam = ""
        if cmds.objExists("Cam_Grp"):
            cams = cmds.listRelatives("Cam_Grp", c=True)
            if cams:
                your_cam = cams[0]

        # 设置相机渲染属性
        cams = cmds.ls(type='camera')
        for cam in cams:
            if cam != your_cam:
                cmds.setAttr(f"{cam}.rnd", 0)
            cmds.setAttr(f"{your_cam}.rnd", 1)

        # 执行 playblast
        cmds.playblast(
            filename=mov_path,
            format="qt",
            clearCache=1,
            showOrnaments=1,
            fp=4,
            fo=1,
            percent=100,
            compression="Video",
            quality=50,
            widthHeight=[1920, 1080]
        )
