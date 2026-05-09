"""简单批量 FBX 导出插件"""
from dataclasses import dataclass
from core.plugin_registry import register


@dataclass
class SimpleBatchFBXConfig:
    """简单批量 FBX 导出配置"""
    out_path: str = ""  # 输出路径，空则使用场景路径
    cam_grp_name: str = "Cam_Grp"  # 相机组名
    char_grp_name: str = "Char_Grp"  # 角色组名


@register("maya", "simple_batch_fbx", "Simple batch export to FBX format")
class SimpleBatchFBX:
    """简单批量 FBX 导出插件"""
    config_class = SimpleBatchFBXConfig

    def run(self, filename: str, config: SimpleBatchFBXConfig):
        """执行导出"""
        import os
        import maya.cmds as cmds

        # 加载插件
        try:
            cmds.loadPlugin("fbxmaya.mll")
        except RuntimeError:
            pass

        self.out_path = config.out_path
        self.cam_grp_name = config.cam_grp_name
        self.char_grp_name = config.char_grp_name
        self.start_time = cmds.playbackOptions(q=1, min=1)
        self.end_time = cmds.playbackOptions(q=1, max=1)

        # 打开文件
        curscenepath, curscenefile = os.path.split(cmds.file(filename, o=True, force=True))
        self.exportpath = os.path.join(
            config.out_path if config.out_path else curscenepath,
            f"{os.path.splitext(curscenefile)[0]}_fbx/"
        )

        # 烘焙曲线
        self._bake_curves()

        # 创建输出目录
        if config.out_path and not os.path.exists(config.out_path):
            os.mkdir(config.out_path)
        if not os.path.exists(self.exportpath):
            os.mkdir(self.exportpath)

        # 导出相机
        if cmds.objExists(config.cam_grp_name):
            cams = cmds.listRelatives(config.cam_grp_name, c=True)
            if cams:
                for cam in cams:
                    try:
                        cmds.select(cam)
                        self._export_camera(cam, cam)
                    except Exception:
                        pass

        # 导出角色
        if cmds.objExists(config.char_grp_name):
            chars = cmds.listRelatives(config.char_grp_name, c=True, f=1)
            if not chars:
                return
            for char in chars:
                isshow = cmds.getAttr(f"{char}.visibility")
                if not isshow:
                    continue
                cmds.select(char)
                cmds.parent(w=True)
                char = char[len(f"|{config.char_grp_name}"):]
                ls = cmds.listRelatives(char, f=1)
                if not ls:
                    continue
                for j in ls:
                    if j.endswith("root"):
                        self._export_fbx_file(char, j)

    def _get_export_name(self, fbxname: str) -> str:
        """获取导出文件名（自动处理重名）"""
        exportname = f"{self.exportpath}{fbxname}_Ani.fbx"
        count = 1
        while os.path.exists(exportname):
            exportname = f"{self.exportpath}{fbxname}_Ani{count}.fbx"
            count += 1
        return exportname

    def _export_fbx_file(self, rootname: str, groupname: str):
        """导出 FBX 文件"""
        import maya.cmds as cmds

        # 获取关节
        jnts = cmds.listRelatives(groupname, allDescendents=1, type="joint", f=1)
        if jnts:
            jnts.append(groupname)
        else:
            jnts = [groupname]

        fbxname = rootname.split(":")[-1]

        # 选择并烘焙
        cmds.select(groupname, hi=1)
        cmds.BakeSimulation(hi="below")
        cmds.select(jnts)

        # 导出
        exportfilename = self._get_export_name(fbxname)
        cmds.file(
            exportfilename,
            force=True,
            options="v=0;",
            typ="FBX export",
            pr=True,
            es=True
        )

    def _export_camera(self, cam: str, cam_shape: str):
        """导出相机"""
        import maya.cmds as cmds

        cam_name = "cam_rig"
        cmds.polyPlane(n=cam_name, sx=1, sy=1)
        cmds.parentConstraint(cam, cam_name, mo=0)

        # 添加焦距属性
        cmds.addAttr(cam_name, ln='focalLength', at='float', dv=0)
        cmds.setAttr(f"{cam_name}.focalLength", keyable=1)
        cmds.connectAttr(f"{cam_shape}.focalLength", f"{cam_name}.focalLength")

        # 烘焙并导出
        cmds.BakeSimulation()
        cmds.file(
            os.path.join(self.exportpath, "cam_Ani.fbx"),
            force=1,
            options="v=0;",
            typ="FBX export",
            pr=1,
            es=1
        )
        cmds.delete(cam_name)

    def _bake_curves(self):
        """烘焙曲线"""
        import maya.cmds as cmds

        type_anim_curves = cmds.ls(type="blendShape")
        if not type_anim_curves:
            return

        cmds.select(type_anim_curves)
        cmds.bakeResults(
            type_anim_curves,
            t=(self.start_time, self.end_time),
            mr=1, ral=0, rba=0, bol=0, pok=1, sm=1, sb=1, s=1, dic=1, cp=0
        )
