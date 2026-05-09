import sys
import os
import traceback
import importlib
import logging
import pkgutil

from PyQt5.QtWidgets import QSplashScreen, QApplication, QTabWidget, QWidget, QVBoxLayout
from PyQt5.QtGui import QPixmap, QIcon
from PyQt5.QtCore import Qt

from core.windows import MyWindow


def discover_addons():
    """使用 pkgutil 自动发现所有 addon"""
    addons = []
    try:
        import addons as addons_pkg
        for importer, modname, ispkg in pkgutil.iter_modules(addons_pkg.__path__):
            if ispkg and not modname.startswith('_'):
                addons.append(modname)
    except ImportError:
        pass
    return addons


class MySplashScreen(QSplashScreen):
    """启动画面"""
    def mousePressEvent(self, event):
        pass


class MainWindow(QWidget):
    """主窗口容器"""

    def __init__(self):
        super().__init__()
        self.setGeometry(100, 100, 400, 500)
        self.setWindowTitle("SysFarm")
        self.sys_icon = QIcon('assets/appicon.png')
        self.setWindowIcon(self.sys_icon)

        layout = QVBoxLayout()
        tab_widget = QTabWidget()

        # 加载所有 addon
        for addon_name in discover_addons():
            try:
                # 动态导入 runner 模块
                runner_module = importlib.import_module(f"addons.{addon_name}.runner")
                runner_class = getattr(runner_module, f"{addon_name.capitalize()}Runner")

                # 创建 runner 实例获取配置
                runner = runner_class()

                # 创建窗口
                window = MyWindow(
                    name=runner.name,
                    software_path=runner.software_path,
                    executable_path=runner.executable_path,
                    software_type=runner.software_type
                )
                tab_widget.addTab(window, runner.name)

            except Exception as e:
                logging.error(f"Error loading addon {addon_name}: {traceback.format_exc()}")

        layout.addWidget(tab_widget)
        self.setLayout(layout)


def run():
    """程序入口"""
    try:
        logging.basicConfig(
            filename='sysfarm.txt',
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s - %(funcName)s',
            level=logging.ERROR
        )

        app = QApplication(sys.argv)

        # 启动画面
        splash = MySplashScreen()
        if os.path.exists('assets/splash.png'):
            splash.setPixmap(QPixmap('assets/splash.png').scaled(256, 256))
        splash.showMessage("loading...", Qt.AlignLeft | Qt.AlignBottom, Qt.black)
        splash.show()
        app.processEvents()

        # 主窗口
        window = MainWindow()
        splash.finish(window)
        splash.deleteLater()
        window.show()

        sys.exit(app.exec_())

    except Exception as e:
        from tkinter import messagebox
        logging.error(traceback.format_exc())
        messagebox.showerror('Error', traceback.format_exc())
