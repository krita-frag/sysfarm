from PyQt5.QtWidgets import QWidget, QToolButton, QScrollArea, QSizePolicy, QFrame, QVBoxLayout
from PyQt5.QtCore import Qt, QPropertyAnimation, QAbstractAnimation, QParallelAnimationGroup

class MyCollapsibleBox(QWidget):
    def __init__(self, title="", parent=None):
        super(MyCollapsibleBox, self).__init__(parent)

        self.toggle_button = QToolButton(
            text=title, checkable=True, checked=False
        )
        self.toggle_button.setStyleSheet("QToolButton { border: none; }")
        self.toggle_button.setToolButtonStyle(
            Qt.ToolButtonTextBesideIcon
        )
        self.toggle_button.setArrowType(Qt.RightArrow)
        self.toggle_button.pressed.connect(self.on_pressed)

        self.toggle_animation = QParallelAnimationGroup(self)

        self.content_area = QScrollArea(maximumHeight=0, minimumHeight=0)
        self.content_area.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Fixed
        )
        self.content_area.setFrameShape(QFrame.NoFrame)
        self.content_area.setWidgetResizable(True)

        lay = QVBoxLayout(self)
        lay.setSpacing(0)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(self.toggle_button)
        lay.addWidget(self.content_area)

        self.toggle_animation.addAnimation(
            QPropertyAnimation(self, b"minimumHeight")
        )
        self.toggle_animation.addAnimation(
            QPropertyAnimation(self, b"maximumHeight")
        )
        self.toggle_animation.addAnimation(
            QPropertyAnimation(self.content_area, b"maximumHeight")
        )

        self.content_layout = None
        self.content_height = 0

    def on_pressed(self):
        checked = self.toggle_button.isChecked()
        self.toggle_button.setArrowType(
            Qt.DownArrow if not checked else Qt.RightArrow
        )
        self.toggle_animation.setDirection(
            QAbstractAnimation.Forward
            if not checked
            else QAbstractAnimation.Backward
        )
        self.toggle_animation.start()

    def setContentLayout(self, layout):
        """设置内容布局"""
        lay = self.content_area.layout()
        if lay:
            for i in range(lay.count()):
                item = lay.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()

        self.content_layout = layout
        self.content_area.setLayout(layout)

        self._update_animation_values()

    def _update_animation_values(self):
        """更新动画高度值"""
        collapsed_height = self.toggle_button.sizeHint().height() + 20

        if self.content_layout:
            # 确保内容布局已经计算好大小
            self.content_layout.update()
            content_height = self.content_layout.sizeHint().height()
        else:
            content_height = 0

        self.content_height = content_height

        for i in range(self.toggle_animation.animationCount()):
            animation = self.toggle_animation.animationAt(i)
            animation.setDuration(500)
            animation.setStartValue(collapsed_height)
            animation.setEndValue(collapsed_height + content_height)

        content_animation = self.toggle_animation.animationAt(
            self.toggle_animation.animationCount() - 1
        )
        content_animation.setDuration(500)
        content_animation.setStartValue(0)
        content_animation.setEndValue(content_height)

    def showEvent(self, event):
        """当显示时重新计算高度"""
        super().showEvent(event)
        self._update_animation_values()
        # 如果当前是展开状态，设置正确的高度
        if self.toggle_button.isChecked():
            self._set_expanded_height()

    def _set_expanded_height(self):
        """设置展开时的高度"""
        collapsed_height = self.toggle_button.sizeHint().height() + 20
        total_height = collapsed_height + self.content_height
        self.setMinimumHeight(total_height)
        self.setMaximumHeight(total_height)
        self.content_area.setMaximumHeight(self.content_height)
        self.content_area.setMinimumHeight(self.content_height)