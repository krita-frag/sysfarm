"""批量 ABC 导出插件（完整版）"""
from dataclasses import dataclass
from core.plugin_registry import register


@dataclass
class BatchExportABCFullConfig:
    """批量 ABC 导出配置"""
    out_path: str = ""  # 输出路径，空则使用场景路径
    export_cam: bool = True  # 是否导出相机
    export_char: bool = True  # 是否导出角色


@register("maya", "batch_export_abc_full", "Batch export camera and character to ABC format")
class BatchExportABCFull:
    """批量 ABC 导出插件（完整版）"""
    config_class = BatchExportABCFullConfig
    
    def run(self, filename: str, config: BatchExportABCFullConfig):
        """执行导出"""
        import os
        import maya.cmds as cmds
        import maya.mel as mel
        
        # 加载插件
        try:
            cmds.loadPlugin("AbcExport.mll")
        except RuntimeError:
            pass
        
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
        
        self.start_time = cmds.playbackOptions(q=1, min=1)
        self.end_time = cmds.playbackOptions(q=1, max=1)
        
        # 导出相机
        if config.export_cam:
            self._batch_export_cam()
        
        # 导出角色
        if config.export_char:
            self._batch_export_char()
    
    def _get_export_name(self, fbxname: str) -> str:
        """获取导出文件名（自动处理重名）"""
        exportname = f"{self.exportpath}{fbxname}_Ani.abc"
        count = 1
        while os.path.exists(exportname):
            exportname = f"{self.exportpath}{fbxname}_Ani{count}.abc"
            count += 1
        return exportname
    
    def _export_camera(self, camera_old: str):
        """导出相机"""
        import maya.cmds as cmds
        import maya.mel as mel
        
        # 创建新相机
        new_camera = cmds.camera()[0]
        new_camera_name = f"{camera_old}_abc"
        cmds.rename(new_camera, new_camera_name)
        
        # 添加约束和连接
        cmds.parentConstraint(camera_old, new_camera_name, w=True)
        cmds.scaleConstraint(camera_old, new_camera_name, w=True)
        
        # 连接相机属性
        attrs = [
            "focalLength", "horizontalFilmAperture", "verticalFilmAperture",
            "lensSqueezeRatio", "fStop", "focusDistance", "shutterAngle", "centerOfInterest"
        ]
        for attr in attrs:
            cmds.connectAttr(f"{camera_old}.{attr}", f"{new_camera_name}.{attr}")
        
        # 烘焙动画
        cmds.bakeResults(simulation=True, time=(self.start_time, self.end_time))
        
        # 导出 ABC
        exportfilename = self._get_export_name("cam")
        mel.eval(f'AbcExport -j "-frameRange {self.start_time} {self.end_time} -root {new_camera_name} -file {exportfilename}"')
    
    def _export_abc(self, char: str, obj: str):
        """导出 ABC"""
        import maya.mel as mel
        
        sl = char.split(":")
        name = sl[0] if len(sl) <= 2 else sl[-2]
        exportfilename = self._get_export_name(name)
        
        mel.eval(f'AbcExport -j "-frameRange {self.start_time} {self.end_time} -root {obj} -file {exportfilename}"')
    
    def _batch_export_char(self):
        """批量导出角色"""
        import maya.cmds as cmds
        
        if not cmds.objExists("Char_Grp"):
            return
        
        chars = cmds.listRelatives("Char_Grp", c=True)
        if not chars:
            return
        
        for char in chars:
            isshow = cmds.getAttr(f"{char}.visibility")
            if not isshow:
                continue
            
            objs = cmds.listRelatives(char, c=True, f=True)
            for obj in objs:
                if obj.endswith("mod"):
                    self._export_abc(char, obj)
    
    def _batch_export_cam(self):
        """批量导出相机"""
        import maya.cmds as cmds
        
        if not cmds.objExists("Cam_Grp"):
            return
        
        cams = cmds.listRelatives("Cam_Grp", c=True)
        if not cams:
            return
        
        # 解析时间范围
        cam = cams[0].split("_")
        if len(cam) >= 3:
            end_time = cam[2][1:]
            start_time = cam[1][1:]
            cmds.playbackOptions(ast=start_time, aet=end_time)
        
        self._export_camera(cams[0])
