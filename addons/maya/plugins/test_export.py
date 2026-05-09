"""测试导出插件"""
from dataclasses import dataclass
from core.plugin_registry import register


@dataclass
class TestExportConfig:
    """测试导出配置"""
    out_path: str = ""  # 输出路径


@register("maya", "test_export", "Test export plugin with camera bake")
class TestExport:
    """测试导出插件"""
    config_class = TestExportConfig

    def run(self, filename: str, config: TestExportConfig):
        """执行测试导出"""
        import os
        import maya.cmds as cmds
        import maya.OpenMaya as om

        # 加载插件
        try:
            cmds.loadPlugin("AbcExport.mll")
        except RuntimeError:
            pass

        # 打开文件
        curscenepath, curscenefile = os.path.split(cmds.file(filename, o=True, force=True))
        exportpath = os.path.join(
            curscenepath,
            f"{os.path.splitext(curscenefile)[0]}_abc/"
        )

        # 创建输出目录
        if not os.path.exists(exportpath):
            os.mkdir(exportpath)

        # 获取时间范围
        start_time = int(cmds.playbackOptions(q=1, min=1))
        end_time = int(cmds.playbackOptions(q=1, max=1))

        # 导出选中的对象
        for obj in cmds.ls(selection=True):
            cam = cmds.listRelatives(obj)[0]
            if cmds.nodeType(cam) == "camera":
                obj = self._bake_camera(obj)

            sl = obj.split(":")
            name = sl[0] if len(sl) <= 2 else sl[-2]
            exportfilename = self._get_export_name(exportpath, name, start_time, end_time)

            cmds.AbcExport(j=f"-frameRange {start_time} {end_time} -root {obj} -file {exportfilename} -sn -uv -ws -wv -wuvs")

    def _bake_camera(self, camera_old: str) -> str:
        """烘焙相机"""
        import maya.cmds as cmds

        # 创建新相机
        new_camera = cmds.camera()[0]
        new_camera_name = f"{camera_old}_abc"
        cmds.rename(new_camera, new_camera_name)

        # 添加约束
        cmds.parentConstraint(camera_old, new_camera_name, w=True)
        cmds.scaleConstraint(camera_old, new_camera_name, w=True)

        # 连接属性
        attrs = [
            "focalLength", "horizontalFilmAperture", "verticalFilmAperture",
            "lensSqueezeRatio", "fStop", "focusDistance", "shutterAngle", "centerOfInterest"
        ]
        for attr in attrs:
            cmds.connectAttr(f"{camera_old}.{attr}", f"{new_camera_name}.{attr}")

        # 烘焙动画
        start = cmds.playbackOptions(q=1, min=1)
        end = cmds.playbackOptions(q=1, max=1)
        cmds.bakeResults(simulation=True, time=(start, end))

        return new_camera_name

    def _get_export_name(self, exportpath: str, fbxname: str, start_time: int, end_time: int) -> str:
        """获取导出文件名（自动处理重名）"""
        exportname = f"{exportpath}{fbxname}_{start_time}_{end_time}_Ani.abc"
        count = 1
        while os.path.exists(exportname):
            exportname = f"{exportpath}{fbxname}_{start_time}_{end_time}_Ani{count}.abc"
            count += 1
        return exportname
