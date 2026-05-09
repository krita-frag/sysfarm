"""导出地图插件（FBX 格式）"""
from dataclasses import dataclass
from core.plugin_registry import register


@dataclass
class ExportMapConfig:
    """导出地图配置"""
    out_path: str = ""  # 输出路径，空则使用场景路径


@register("maya", "export_map", "Export map to FBX format")
class ExportMap:
    """导出地图插件"""
    config_class = ExportMapConfig

    def run(self, filename: str, config: ExportMapConfig):
        """执行导出"""
        import os
        import maya.cmds as cmds

        # 加载插件
        try:
            cmds.loadPlugin("fbxmaya.mll")
        except RuntimeError:
            pass

        self.out_path = config.out_path

        # 打开文件
        curscenepath, curscenefile = os.path.split(cmds.file(filename, o=True, force=True))
        self.exportpath = os.path.join(
            config.out_path if config.out_path else curscenepath,
            f"{os.path.splitext(curscenefile)[0]}_fbx/"
        )

        # 创建输出目录
        if config.out_path and not os.path.exists(config.out_path):
            os.mkdir(config.out_path)
        if not os.path.exists(self.exportpath):
            os.mkdir(self.exportpath)

        # 导出地图
        if cmds.objExists("Map_Grp"):
            cmds.select("Map_Grp")
            self._export_fbx_file("Map")

    def _get_export_name(self, fbxname: str) -> str:
        """获取导出文件名（自动处理重名）"""
        exportname = f"{self.exportpath}{fbxname}_Ani.fbx"
        count = 1
        while os.path.exists(exportname):
            exportname = f"{self.exportpath}{fbxname}_Ani{count}.fbx"
            count += 1
        return exportname

    def _export_fbx_file(self, rootname: str):
        """导出 FBX 文件"""
        import maya.cmds as cmds

        fbxname = rootname.split(":")[-1]
        exportfilename = self._get_export_name(fbxname)

        cmds.file(
            exportfilename,
            force=True,
            options="",
            typ="FBX export",
            pr=True,
            es=True
        )
