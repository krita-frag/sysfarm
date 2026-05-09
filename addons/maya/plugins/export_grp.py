"""导出组插件（ABC 格式）"""
from dataclasses import dataclass
from core.plugin_registry import register


@dataclass
class ExportGrpConfig:
    """导出组配置"""
    out_path: str = ""  # 输出路径，空则使用场景路径
    grp_name: str = "Other_Grp"  # 组名
    split: int = 1  # 是否拆分导出（1=整体导出，其他=逐个导出）


@register("maya", "export_grp", "Export specified group to ABC format")
class ExportGrp:
    """导出组插件"""
    config_class = ExportGrpConfig

    def run(self, filename: str, config: ExportGrpConfig):
        """执行导出"""
        import os
        import maya.cmds as cmds

        # 加载插件
        try:
            cmds.loadPlugin("AbcExport.mll")
        except RuntimeError:
            pass

        self.out_path = config.out_path
        self.grp_name = config.grp_name
        self.split = config.split
        self.start_time = cmds.playbackOptions(q=1, min=1)
        self.end_time = cmds.playbackOptions(q=1, max=1)

        # 打开文件
        curscenepath, curscenefile = os.path.split(cmds.file(filename, o=True, force=True))
        self.exportpath = os.path.join(
            config.out_path if config.out_path else curscenepath,
            f"{os.path.splitext(curscenefile)[0]}_abc/"
        )

        # 创建输出目录
        if config.out_path and not os.path.exists(config.out_path):
            os.mkdir(config.out_path)
        if not os.path.exists(self.exportpath):
            os.mkdir(self.exportpath)

        # 批量导出
        self._batch_export_char()

    def _get_export_name(self, fbxname: str) -> str:
        """获取导出文件名（自动处理重名）"""
        exportname = f"{self.exportpath}{fbxname}_Ani.abc"
        count = 1
        while os.path.exists(exportname):
            exportname = f"{self.exportpath}{fbxname}_Ani{count}.abc"
            count += 1
        return exportname

    def _export_abc(self, char: str, obj: str):
        """导出 ABC"""
        import maya.cmds as cmds

        sl = char.split(":")
        name = sl[0] if len(sl) <= 2 else sl[-2]
        exportfilename = self._get_export_name(name)

        cmds.AbcExport(j=f"-uvWrite -writeFaceSets -worldSpace -writeUVSets -ro -frameRange {self.start_time} {self.end_time} -root {obj} -file {exportfilename}")

    def _batch_export_char(self):
        """批量导出角色"""
        import maya.cmds as cmds

        if not cmds.objExists(self.grp_name):
            return

        # 整体导出
        if self.split == 1:
            self._export_abc(self.grp_name, self.grp_name)
            return

        # 逐个导出
        chars = cmds.listRelatives(self.grp_name, c=True)
        if not chars:
            return

        for char in chars:
            isshow = cmds.getAttr(f"{char}.visibility")
            if not isshow:
                continue

            objs = cmds.listRelatives(char, c=True, f=True)
            for obj in objs:
                self._export_abc(char, obj)
