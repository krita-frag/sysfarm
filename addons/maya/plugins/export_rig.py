"""导出 Rig 插件（FBX 格式）"""
from dataclasses import dataclass
from core.plugin_registry import register


@dataclass
class ExportRigConfig:
    """导出 Rig 配置"""
    pass  # 无额外参数


@register("maya", "export_rig", "Export rig to FBX format")
class ExportRig:
    """导出 Rig 插件"""
    config_class = ExportRigConfig

    def run(self, filename: str, config: ExportRigConfig):
        """执行导出"""
        import os
        import maya.cmds as cmds

        # 加载插件
        try:
            cmds.loadPlugin("fbxmaya.mll")
        except RuntimeError:
            pass

        # 打开文件
        curscenepath, _ = os.path.split(cmds.file(filename, o=True, force=True))
        self.scenefilename = cmds.listRelatives("root", parent=True)[0]
        self.exportpath = os.path.join(curscenepath, "rig/")

        # 创建输出目录
        if not os.path.exists(self.exportpath):
            os.mkdir(self.exportpath)

        # 处理并导出
        self._process("root")
        cmds.delete("rig")
        cmds.select(all=1)
        cmds.file(
            os.path.join(self.exportpath, f"{self.scenefilename}_Rig.fbx"),
            force=True,
            options="v=0;",
            typ="FBX export",
            pr=True,
            es=True
        )

    def _process(self, groupname: str):
        """处理组，断开连接"""
        import maya.cmds as cmds

        cmds.select(groupname, hi=1)
        objs = cmds.ls(selection=True)

        all_connections = [
            'rotateX', 'rotateY', 'rotateZ',
            'scaleX', 'scaleY', 'scaleZ',
            'translateX', 'translateY', 'translateZ'
        ]

        for obj in objs:
            for conn in all_connections:
                if not cmds.connectionInfo(f"{obj}.{conn}", isDestination=1):
                    continue
                destination = cmds.connectionInfo(f"{obj}.{conn}", ged=1)
                src = cmds.connectionInfo(destination, sourceFromDestination=1)
                cmds.disconnectAttr(src, destination)
