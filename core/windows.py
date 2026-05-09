"""主窗口 - 使用新插件架构"""
import importlib
import os
import subprocess
import platform
import socket
import time
import traceback
import logging
import random
from threading import Thread
from dataclasses import fields

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QFormLayout, QVBoxLayout, QHBoxLayout,
    QPushButton, QFileDialog, QStackedLayout, QMenu, QComboBox,
    QLineEdit, QSplitter, QProgressBar, QApplication, QShortcut,
    QMessageBox, QStatusBar, QLabel, QSizePolicy
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon, QKeySequence

from .mycollapsiblebox import MyCollapsibleBox
from .server.listenServer import ListenServer
from .mylistwidget import MyListWidget
from .mylineedit import MyLineEdit
from .plugin_registry import PluginRegistry
from .base_runner import BaseRunner


class MyWindow(QMainWindow):
    """主窗口类"""
    
    def __init__(self, name: str, software_path: str, executable_path: str, software_type: str = "maya"):
        super().__init__()
        self.name = name
        self.software_path = software_path
        self.executable_path = executable_path
        self.software_type = software_type
        
        # 任务队列
        self.task_queue = []
        self.item_values = []
        self.status_dic = {}
        self.running = False
        self.worker_thread = None
        
        # 系统设置
        self.sys_icon = QIcon('assets/appicon.png')
        self.listen_port = self._get_listen_port()
        self.current_plugin = None
        self.current_config = {}
        
        self._init_ui()
        self._init_plugin_selector()
        self._init_server()
        
        # 快捷键
        self.shortcut_f5 = QShortcut(QKeySequence("F5"), self)
        self.shortcut_f5.activated.connect(self._refresh_plugins)
    
    def _get_listen_port(self) -> int:
        """获取可用端口"""
        port = random.randrange(1024, 65336)
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(('localhost', port))
                return port
            except OSError:
                return self._get_listen_port() if port < 60000 else 7788
    
    def _init_server(self):
        """初始化监听服务器"""
        self.listen_server = ListenServer(self.listen_port)
        self.listen_server.taskMessage.connect(self._on_task_status_changed)
        self.listen_server.poolMessage.connect(self._on_pool_status_changed)
        self.listen_server.start()

    def _get_runner_class(self):
        """获取对应软件类型的 Runner 类"""
        try:
            runner_module = importlib.import_module(f"addons.{self.software_type}.runner")
            runner_class_name = f"{self.software_type.capitalize()}Runner"
            return getattr(runner_module, runner_class_name)
        except Exception:
            return None

    def _init_ui(self):
        """初始化 UI"""
        self.setWindowTitle(f"SysFarm - {self.name}")
        
        # 插件选择器
        self.plugin_combo = QComboBox(self)
        self.plugin_combo.currentIndexChanged.connect(self._on_plugin_changed)
        
        # 参数面板
        params_widget = QWidget(self)
        self.params_layout = QStackedLayout()
        self.params_layout.setContentsMargins(0, 0, 0, 0)
        self.params_layout.setSpacing(0)
        params_widget.setLayout(self.params_layout)
        
        # 软件路径
        self.path_edit = MyLineEdit(self)
        self.path_edit.setText(self.software_path)
        self.path_button = QPushButton("...", self)
        self.path_button.setMaximumWidth(36)
        self.path_button.clicked.connect(self._on_path_clicked)
        
        # 文件列表
        self.list_widget = MyListWidget(self)
        self.list_widget.itemAdded.connect(self._on_item_added)
        self.list_widget.itemDoubleClicked.connect(self._on_file_double_clicked)
        self.list_widget.setContextMenuPolicy(Qt.CustomContextMenu)
        self.list_widget.customContextMenuRequested.connect(self._show_context_menu)
        
        # 提交按钮
        self.submit_button = QPushButton("Submit", self)
        self.submit_button.clicked.connect(self._on_submit)
        self.submit_button.setEnabled(False)
        
        # 进度条
        self.status_progress = QProgressBar(self)
        self.status_progress.setAlignment(Qt.AlignCenter)
        self.status_progress.setValue(0)
        self.status_progress.setFormat("")
        
        # 布局组装
        self._setup_layout(params_widget)
        self._init_status_bar()
    
    def _setup_layout(self, params_widget):
        """设置布局"""
        # 路径布局
        path_layout = QHBoxLayout()
        path_layout.setContentsMargins(0, 0, 0, 0)
        path_layout.addWidget(self.path_edit)
        path_layout.addWidget(self.path_button)
        path_widget = QWidget()
        path_widget.setLayout(path_layout)
        
        # 内容区域
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        content_layout.addWidget(self.list_widget)
        content_widget = QWidget()
        content_widget.setLayout(content_layout)
        
        # 提交区域
        submit_layout = QHBoxLayout()
        submit_layout.setContentsMargins(0, 0, 0, 0)
        submit_layout.addWidget(self.submit_button)
        submit_widget = QWidget()
        submit_widget.setLayout(submit_layout)
        
        # 底部区域
        tail_layout = QVBoxLayout()
        tail_layout.setSpacing(5)
        tail_layout.setContentsMargins(5, 8, 5, 8)
        tail_layout.addWidget(path_widget)
        tail_layout.addWidget(content_widget)
        tail_layout.addWidget(self.status_progress)
        tail_layout.addWidget(submit_widget)
        tail_widget = QWidget()
        tail_widget.setLayout(tail_layout)

        # 参数面板和底部区域放入分割器
        splitter = QSplitter(Qt.Vertical)
        splitter.setStretchFactor(0, 3)
        splitter.addWidget(params_widget)
        splitter.addWidget(tail_widget)

        # 主布局
        main_layout = QVBoxLayout()
        main_layout.setSpacing(2)
        main_layout.setContentsMargins(5, 15, 5, 15)
        main_layout.addWidget(self.plugin_combo)
        main_layout.addWidget(splitter)
        
        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)
    
    def _init_status_bar(self):
        """初始化状态栏"""
        status_bar = QStatusBar(self)
        info = QLabel(f'localhost:{self.listen_port}')
        info.setAlignment(Qt.AlignRight)
        status_bar.addPermanentWidget(info)
        self.setStatusBar(status_bar)
    
    def _init_plugin_selector(self):
        """初始化插件选择器"""
        runner_class = self._get_runner_class()
        if runner_class:
            runner_class.load_plugins()
        
        # 获取该软件的所有插件
        plugins = PluginRegistry.list_by_software(self.software_type)
        self.plugin_combo.clear()
        self.plugin_combo.addItems(plugins)
        
        # 初始化参数面板
        self._clear_params_widget()
        for plugin_name in plugins:
            self._create_params_panel(plugin_name)
    
    def _create_params_panel(self, plugin_name: str):
        """创建参数面板"""
        plugin_info = PluginRegistry.get(plugin_name)
        if not plugin_info:
            return
        
        # 获取配置字段
        config_fields = fields(plugin_info.config_class)
        
        if not config_fields:
            # 无参数
            widget = QWidget(self)
            widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            self.params_layout.addWidget(widget)
            return
        
        # 创建表单布局
        form_widget = QWidget()
        form_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        form_layout = QFormLayout(form_widget)
        form_layout.setLabelAlignment(Qt.AlignRight)
        form_layout.setContentsMargins(10, 10, 10, 10)

        # 存储当前配置值
        config_values = {}

        for field in config_fields:
            default_value = field.default if field.default is not field.default_factory else ""
            line_edit = QLineEdit(self)
            line_edit.setText(str(default_value).strip('"\''))
            line_edit.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

            # 绑定值变化
            field_name = field.name
            line_edit.textChanged.connect(
                lambda text, name=field_name: self._on_param_changed(name, text)
            )

            form_layout.addRow(field.name, line_edit)
            config_values[field.name] = default_value

        # 存储配置值引用
        self.current_config = config_values

        # 包装在可折叠框中
        box = MyCollapsibleBox(title="Parameters")
        box.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        
        # 创建简单布局 - 去掉复杂的嵌套
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        content_layout.addWidget(form_widget)
        
        box.setContentLayout(content_layout)
        self.params_layout.addWidget(box)
    
    def _clear_params_widget(self):
        """清空参数面板"""
        while self.params_layout.count():
            item = self.params_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
    
    def _on_param_changed(self, name: str, value: str):
        """参数值变化"""
        self.current_config[name] = value
    
    def _on_plugin_changed(self, index: int):
        """插件切换"""
        self.params_layout.setCurrentIndex(index)
        plugin_name = self.plugin_combo.itemText(index)
        self.current_plugin = plugin_name
        
        # 重置配置值
        plugin_info = PluginRegistry.get(plugin_name)
        if plugin_info:
            self.current_config = PluginRegistry.get_config_defaults(plugin_name)
        
        # 获取当前显示的参数面板
        current_widget = self.params_layout.currentWidget()
        if current_widget:
            # 如果是可折叠框，触发重新计算
            if hasattr(current_widget, '_update_animation_values'):
                current_widget._update_animation_values()
            # 强制重新布局
            current_widget.updateGeometry()
            current_widget.adjustSize()
        
        # 更新父级布局
        self.updateGeometry()
    
    def _on_item_added(self, item):
        """文件添加"""
        if item in self.item_values:
            return
        self.item_values.append(item)
        self.list_widget.addMyItem(item, "WAIT")
        self.submit_button.setEnabled(self.list_widget.count() != 0)
    
    def _on_file_double_clicked(self, item):
        """文件双击"""
        file_path = os.path.abspath(item.name)
        if platform.system() == "Windows":
            subprocess.Popen(f'explorer /select,"{file_path}"')
    
    def _show_context_menu(self, pos):
        """显示右键菜单"""
        if self.running:
            return
        item = self.list_widget.itemAt(pos)
        if item:
            menu = QMenu()
            delete_action = menu.addAction("Delete")
            delete_action.triggered.connect(self._delete_selected_items)
            menu.exec_(self.list_widget.mapToGlobal(pos))
    
    def _delete_selected_items(self):
        """删除选中项"""
        for item in self.list_widget.selectedItems():
            index = self.list_widget.row(item)
            self.list_widget.takeItem(index)
            self.item_values.pop(index)
        self.submit_button.setEnabled(self.list_widget.count() != 0)
    
    def _on_path_clicked(self):
        """路径选择"""
        filename, _ = QFileDialog.getOpenFileName(
            self, 'Open file', self.path_edit.text(), 'EXE files (*.exe)'
        )
        if filename:
            self.path_edit.setText(filename)
    
    def _refresh_plugins(self):
        """刷新插件列表"""
        self._init_plugin_selector()
    
    def _on_submit(self):
        """提交任务"""
        if not self.current_plugin:
            QMessageBox.warning(self, "Warning", "Please select a plugin")
            return
        
        plugin_info = PluginRegistry.get(self.current_plugin)
        if not plugin_info:
            QMessageBox.warning(self, "Warning", f"Plugin {self.current_plugin} not found")
            return
        
        # 禁用提交按钮
        self.submit_button.setEnabled(False)
        self.running = True
        
        # 准备任务队列
        self.task_queue = self.item_values.copy()
        self._reset_all_status()
        
        # 设置进度条
        self.status_progress.setRange(0, len(self.task_queue))
        self.status_progress.setFormat("Running...")
        self.status_progress.setValue(0)
        
        # 启动工作线程
        self.worker_thread = Thread(target=self._work_thread, args=(plugin_info,))
        self.worker_thread.start()
    
    def _work_thread(self, plugin_info):
        """工作线程"""
        import importlib
        start_time = time.time()

        try:
            # 动态导入对应的 runner
            runner_module = importlib.import_module(f"addons.{self.software_type}.runner")
            runner_class = getattr(runner_module, f"{self.software_type.capitalize()}Runner")

            runner = runner_class(
                self.path_edit.text(),
                self.executable_path,
                "127.0.0.1",
                self.listen_port,
                os.getcwd()
            )
            
            # 执行批量任务
            for filename in self.task_queue:
                runner.run(
                    f"addons.{self.software_type}.plugins.{plugin_info.name}",
                    plugin_info.plugin_class.__name__,
                    filename,
                    self.current_config
                )
                
        except Exception as e:
            logging.error(traceback.format_exc())
            print(f"\033[91mError: {traceback.format_exc()}\033[0m")
        
        finally:
            end_time = time.time()
            msg = f'Take Time: {self._format_time(end_time - start_time)}'
            print(msg)
            self.status_progress.setFormat(msg)
            self.submit_button.setEnabled(True)
            self.running = False
    
    def _format_time(self, seconds: float) -> str:
        """格式化时间"""
        m, s = divmod(int(seconds), 60)
        h, m = divmod(m, 60)
        return f"{h:02d}:{m:02d}:{s:02d}"
    
    def _reset_all_status(self):
        """重置所有状态"""
        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            item.setToolTip("")
            if item.status != "WAIT":
                item.setStatusIcon("WAIT")
    
    def _on_task_status_changed(self, data: dict):
        """任务状态变化"""
        if not data:
            return
        
        if data.get("name"):
            try:
                index = self.item_values.index(data['name'])
                self.list_widget.statusChanged(index, data['status'])
                
                if data['status'] != "LOADING":
                    self.status_progress.setValue(self.status_progress.value() + 1)
                
                if data.get("message"):
                    msg = data['message'].replace('\\t', '\t').replace('\\n', '\n').replace('\\r', '\r')
                    print(msg)
                    logging.error(msg)
                    self.list_widget.item(index).setToolTip(msg)
                    
            except ValueError:
                pass  # 文件名不在列表中
        else:
            msg = f"{data.get('message', '')} ({self.status_progress.value()}/{len(self.item_values)})"
            print(msg)
            self.status_progress.setFormat(msg)
        
        self.status_progress.update()
    
    def _on_pool_status_changed(self, data: dict):
        """池状态变化（保留接口）"""
        pass
    
    def closeEvent(self, event):
        """关闭事件"""
        if self.running:
            self.hide()
            event.ignore()
        else:
            self.listen_server.stop()
            self.listen_server.wait(2000)
            event.accept()
