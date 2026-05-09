from PyQt5.QtWidgets import QLineEdit
import sys
import platform


class MyLineEdit(QLineEdit):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setAcceptDrops(True)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            path = urls[0].path()[1:]

            # Windows 快捷方式处理
            if path.endswith(".lnk") and platform.system() == "Windows":
                try:
                    import win32com.client
                    shell = win32com.client.Dispatch("WScript.Shell")
                    shortcut = shell.CreateShortCut(path)
                    self.setText(shortcut.Targetpath)
                except ImportError:
                    # win32com 未安装，忽略快捷方式
                    pass
            elif path.endswith(".exe"):
                self.setText(path)
            event.accept()
        else:
            event.ignore()

    def dropEvent(self, event):
        pass
