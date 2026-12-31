# -*- coding: utf-8 -*-
"""Day10 练习：继承 QWidget 创建自定义窗口。"""
import sys
from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout
from PyQt5.QtCore import Qt


class MyWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("继承 QWidget 的窗口")
        self.resize(400, 260)
        layout = QVBoxLayout(self)
        label = QLabel("我是继承自 QWidget 的自定义窗口类")
        label.setAlignment(Qt.AlignCenter)
        layout.addWidget(label)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyWindow()
    window.show()
    sys.exit(app.exec_())
