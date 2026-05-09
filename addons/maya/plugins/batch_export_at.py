"""批量 AT 导出插件（FBX 动画导出）"""
from dataclasses import dataclass
from core.plugin_registry import register


@dataclass
class BatchExportATConfig:
    """批量 AT 导出配置"""
    pass  # 无额外参数


@register("maya", "batch_export_at", "Batch export animation to FBX format")
class BatchExportAT:
    """批量 AT 导出插件"""
    config_class = BatchExportATConfig

    def run(self, filename: str, config: BatchExportATConfig):
        """执行导出"""
        import os
        import maya.cmds as cmds

        # 加载插件
        try:
            cmds.loadPlugin("fbxmaya.mll")
        except RuntimeError:
            pass

        # 打开文件
        curscenepath, curscenefile = os.path.split(cmds.file(filename, o=True, force=True))
        self.scenefilename = os.path.splitext(curscenefile)[0]
        self.exportpath = os.path.join(curscenepath, f"{self.scenefilename}_Ani/")

        # 创建输出目录
        if not os.path.exists(self.exportpath):
            os.mkdir(self.exportpath)

        # 查找并导出
        sels = cmds.ls(typ="transform")
        for sel in sels:
            if sel.endswith("Grp"):
                ls = cmds.listRelatives(sel)
                if not ls:
                    continue
                for j in ls:
                    if j.endswith("root"):
                        self._export_fbx_file(j)

    def _export_fbx_file(self, groupname: str):
        """导出 FBX 文件"""
        import maya.cmds as cmds

        # 获取关节
        jnts = cmds.listRelatives(groupname, allDescendents=1, type="joint")

        # 选择并烘焙
        cmds.select(groupname, hi=1)
        cmds.BakeSimulation(hi="below")
        cmds.select(jnts)

        # 导出
        export_path = os.path.join(self.exportpath, f"{self.scenefilename}.fbx")
        cmds.file(
            export_path,
            force=True,
            options="v=0;",
            typ="FBX export",
            pr=True,
            es=True
        )
