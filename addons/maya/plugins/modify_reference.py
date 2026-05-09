"""修改引用插件"""
from dataclasses import dataclass
from core.plugin_registry import register


@dataclass
class ModifyReferenceConfig:
    """修改引用配置"""
    ref_map_path: str = ""  # 引用映射文件路径
    write_mode: int = 0  # 写入模式（0=修改引用，1=写入映射）


@register("maya", "modify_reference", "Modify scene references based on mapping file")
class ModifyReference:
    """修改引用插件"""
    config_class = ModifyReferenceConfig

    def run(self, filename: str, config: ModifyReferenceConfig):
        """执行修改"""
        import os
        import json
        import maya.cmds as cmds

        # 打开文件
        cmds.file(filename, o=True, force=True)

        # 加载映射
        refmap = {}
        try:
            with open(config.ref_map_path, "r", encoding='UTF-8') as f:
                refmap = json.load(f)
        except (json.JSONDecodeError, FileNotFoundError, OSError):
            pass

        # 获取引用节点
        ref_node = cmds.ls('*RN*', type="reference", r=True)
        self.ref_path_dict = {}
        self.ref_node_dict = {}

        for ref in ref_node:
            try:
                if not cmds.referenceQuery(ref, isLoaded=True):
                    continue
                ref_un_path = cmds.referenceQuery(ref, f=True, wcn=True)
                ref_path = cmds.referenceQuery(ref, f=True)
                self.ref_path_dict[ref_path] = refmap.get(ref_un_path.replace("\\", "/")) or ""
                self.ref_node_dict[ref_path] = ref
                if not refmap.get(ref_un_path):
                    refmap[ref_un_path] = ""
            except Exception as e:
                cmds.warning(e)

        # 写入模式：保存映射文件
        if config.write_mode == 1:
            with open(config.ref_map_path, "w", encoding='UTF-8') as f:
                json.dump(refmap, f, indent=2, sort_keys=True, ensure_ascii=False)
            return

        # 修改引用路径
        for key, value in self.ref_path_dict.items():
            if not value:
                continue
            if not os.path.exists(value):
                continue
            cmds.file(value, loadReference=self.ref_node_dict[key])

        # 保存文件
        cmds.file(force=True, save=True)
