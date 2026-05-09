import os, traceback, subprocess
from PyQt5.QtWidgets import QPlainTextEdit, QWidget, QVBoxLayout
from PyQt5.QtCore import Signal, QThread
from PyQt5.QtGui import QFont, QIcon

class MyThread(QThread):
    updated_text = Signal(str)

    def __init__(self, command):
        super().__init__()
        self.command = command

    def run(self):
        try:
            process= subprocess.Popen(self.command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            for line in iter(process.stdout.readline, b''):
                self.updated_text.emit(line.decode('latin-1').strip())
        except Exception as _:
            from tkinter import messagebox
            messagebox.showerror('Error',traceback.format_exc())

class MyTerminalWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Terminal")
        self.setGeometry(100, 100, 600, 400)

        self.text_edit = QPlainTextEdit(self)
        self.text_edit.setReadOnly(True)
        font = QFont("微软雅黑", 12)
        self.text_edit.setFont(font)


        layout = QVBoxLayout()
        layout.addWidget(self.text_edit)
        

        self.setLayout(layout)

    def appendText(self, text):
        self.text_edit.appendPlainText(text)
    
    def startThread(self, command):
        self._thread = MyThread(command)
        self._thread.updated_text.connect(self.appendText)
        self._thread.start()
        self._thread.wait()
        self.close()

    def stopThread(self):
        self._thread.terminate()