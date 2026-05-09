import os
from PyQt5.QtWidgets import QListWidget, QAbstractItemView, QListWidgetItem, QLabel, QWidget, QHBoxLayout, QProgressBar, QVBoxLayout,QFileDialog
from PyQt5.QtCore import pyqtSignal, QSize, Qt
from PyQt5.QtGui import QMouseEvent, QMovie, QIcon, QPixmap

class Status:
    ERROR = "assets/error.png"
    LOADING = "assets/loading.gif"
    SUCCEED = "assets/succeed.png"
    WAIT = "assets/wait.png"

class MyListWidgetItem(QListWidgetItem):
    def __init__(self, name, status):
        super().__init__()
        self.name = name
        self.status = status
        self._movie = None
        self.widget = QWidget()
        self.layout = QVBoxLayout()
        self.layout.setAlignment(Qt.AlignLeft)
        self.layout.setContentsMargins(0, 0, 0, 0)

        self.contextLayout = QHBoxLayout()
        self.contextWidget = QWidget()
        self.nameLabel = QLabel()
        self.nameLabel.setText(name)
        self.statusLabel = QLabel()
        self.setStatusIcon(status)
        self.contextLayout.addWidget(self.statusLabel)
        self.contextLayout.addWidget(self.nameLabel)
        self.contextLayout.addStretch(1)
        self.contextWidget.setLayout(self.contextLayout)
        # self.progress = QProgressBar()
        # self.progress.setStyleSheet("QProgressBar::chunk{border-radius: 5px;background-color: #009688;}")
        # self.progress.setAlignment(Qt.AlignLeft)
        # self.progress.setMaximum(0)
        # self.progress.setMaximumHeight(10)

        self.layout.addWidget(self.contextWidget)
        # self.layout.addWidget(self.progress)
        # self.layout.setStretchFactor(self.contextWidget, 4)
        # self.layout.setStretchFactor(self.progress, 1)
        self.widget.setLayout(self.layout)
        
        self.setSizeHint(self.widget.sizeHint())
        # self.progress.setMaximumSize(self.sizeHint().width(), 5)
        # self.progress.adjustSize()

    def setStatusIcon(self, status):
        self.status = status
        img = Status.__dict__[self.status]
        if img.endswith(".gif"):
            if self._movie:
                self._movie.stop()
                self._movie.deleteLater()
            self._movie = QMovie(img)
            self._movie.setScaledSize(QSize(32, 32))
            self.statusLabel.setMovie(self._movie)
            self._movie.start()
        else:
            if self._movie:
                self._movie.stop()
                self._movie.deleteLater()
                self._movie = None
            icon = QPixmap(img)
            icon.scaled(32, 32)
            self.statusLabel.setPixmap(icon)

    # def initProgress(self, max):
    #     self.progress.setMaximum(max)
    #     self.progress.setMinimum()
    #     self.progress.setValue(0)
        
    # def setProgress(self, value):
    #     self.progress.setValue(value)
    #     QApplication.processEvents()
    #     self.progress.update()

    def close(self):
       pass
      #  self.progress.close()


class MyListWidget(QListWidget):

  itemAdded = pyqtSignal(str)
  itemRemoved = pyqtSignal(str)
  def __init__(self, parent):
    super(MyListWidget, self).__init__(parent)
    self.setAcceptDrops(True)
    self.setDragEnabled(True)
    self.setDragDropMode(QAbstractItemView.InternalMove)
    self.setSelectionMode(QAbstractItemView.ExtendedSelection)
    self._running = False
    self._dialog = QFileDialog()
    # self._dialog.setOption(QFileDialog.MultiSelection, True)
    # self._dialog.setOption(QFileDialog.ShowDirsOnly, True)
    self._dialog.setFileMode(QFileDialog.DirectoryOnly)
    self._dialog.setFileMode(QFileDialog.ExistingFiles)

      
  def takeItem(self, row):
      item = super().takeItem(row)
      self.itemRemoved.emit(item.name)
      return item
  
  def statusChanged(self, index, status):
      item = self.item(index)
      item.setStatusIcon(status)
  
  def dragEnterEvent(self, event):
    if event.mimeData().hasUrls():
      event.acceptProposedAction()
    else:
      super(MyListWidget, self).dragEnterEvent(event)

  def dragMoveEvent(self, event):
    super(MyListWidget, self).dragMoveEvent(event)
  
  def mouseDoubleClickEvent(self, event):
    if self._running:
      return
    
    filenames, _ = self._dialog.getOpenFileNames(self,'Open file', "",'All files (*.*)')
    if not filenames:
      return
    for filename in filenames:
      self.itemAdded.emit(filename)
    return super().mouseDoubleClickEvent(event)

  def addMyItem(self, name, status):
    item = MyListWidgetItem(name, status)
    self.addItem(item)
    self.setItemWidget(item, item.widget)

  def dropEvent(self, event):
    if self._running:
      return
    if event.mimeData().hasUrls():
      for url in event.mimeData().urls():
        # file = url.path()[1:]
        file_path = url.toLocalFile()
        # if file_path.startswith("//") or file_path.startswith("\\\\"):
        #     print(f"网络位置文件：{file_path}")
        # else:
        #     print(f"本地文件：{file_path}")
        self.itemAdded.emit(file_path)
      event.acceptProposedAction()
    else:
      super(MyListWidget,self).dropEvent(event)