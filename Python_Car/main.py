# -*- coding: utf-8 -*-
"""Day10 项目主界面：AI智能小车控制平台（PyQt5）。

用法：
    python main.py                   # 打开主界面（显示预览图）
    python main.py --ip 192.168.2.2  # 打开并连接小车
"""
import os
import sys
from pathlib import Path

import cv2
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QLineEdit,
    QVBoxLayout, QHBoxLayout,
)


class MainWindow(QWidget):
    def __init__(self, car_ip=None):
        super().__init__()
        self.forwarder = None
        self.setWindowTitle("AI智能小车控制平台")
        self.resize(760, 520)
        self._build_ui()
        self._load_preview()
        if car_ip:
            self.ip_edit.setText(car_ip)
            self.connect_device()

    def _build_ui(self):
        self.setStyleSheet("QWidget { background: #F0F0F0; color: #222222; font-size: 14px; }"
                           "QPushButton { background: #FAFAFA; border: 1px solid #AAAAAA; border-radius: 3px; padding: 4px 10px; }"
                           "QPushButton:hover { background: #E8E8E8; }"
                           "QLineEdit { background: #FFFFFF; border: 1px solid #999999; padding: 3px 5px; }")
        root = QVBoxLayout(self)
        root.setContentsMargins(14, 10, 14, 12)
        root.setSpacing(10)

        # 顶部栏：标题 + 小车IP + 连接按钮
        top = QHBoxLayout()
        title = QLabel("AI智能小车控制平台")
        title.setStyleSheet("font-size: 14px;")
        self.ip_edit = QLineEdit("192.168.137.207")
        self.ip_edit.setFixedWidth(150)
        self.connect_btn = QPushButton("连接设备")
        self.connect_btn.setFixedWidth(90)
        top.addWidget(title)
        top.addStretch(1)
        top.addWidget(QLabel("小车IP"))
        top.addWidget(self.ip_edit)
        top.addWidget(self.connect_btn)
        root.addLayout(top)

        # 下方左右两栏
        content = QHBoxLayout()
        content.setSpacing(12)

        left_col = QVBoxLayout()
        left_col.setSpacing(8)
        left_col.addWidget(QLabel("实时车载画面"))
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.image_label.setMinimumSize(460, 300)
        left_col.addWidget(self.image_label)
        left_col.addStretch(1)

        right_col = QVBoxLayout()
        right_col.setSpacing(8)
        right_col.addWidget(QLabel("小车运动控制"))
        right_col.addStretch(1)

        content.addLayout(left_col, 3)
        content.addLayout(right_col, 2)
        root.addLayout(content, 1)

        self.connect_btn.clicked.connect(self.connect_device)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_from_car)

    def _load_preview(self):
        path = Path(__file__).parent / "Day10_Practice" / "preview.png"
        pixmap = QPixmap(str(path))
        if not pixmap.isNull():
            self.image_label.setPixmap(pixmap.scaledToWidth(460, Qt.SmoothTransformation))

    def connect_device(self):
        ip = self.ip_edit.text().strip()
        if not ip:
            return
        try:
            from command_forwarder import CommandForwarder
            if self.forwarder is not None:
                self.forwarder.stop()
                self.forwarder.car_control.cleanup()
            self.forwarder = CommandForwarder(ip)
            self.timer.start(50)
        except Exception as e:
            print(f"连接设备失败：{e}")

    def _update_from_car(self):
        if self.forwarder is None:
            return
        img = self.forwarder.get_image()
        if img is not None:
            self.update_image(img)

    def update_image(self, rgb_img):
        """将后台线程取得的 RGB 图像显示到左侧标签。"""
        if rgb_img is None:
            return
        try:
            h, w, ch = rgb_img.shape
            q_img = QImage(rgb_img.data, w, h, ch * w, QImage.Format_RGB888).copy()
            pixmap = QPixmap.fromImage(q_img)
            pixmap = pixmap.scaled(self.image_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.image_label.setPixmap(pixmap)
        except Exception as e:
            print(f"图像显示失败：{e}")

    def closeEvent(self, event):
        self.timer.stop()
        if self.forwarder is not None:
            self.forwarder.stop()
            self.forwarder.car_control.cleanup()
        event.accept()


def _relaunch_on_macos_if_needed():
    """macOS 上直接执行 .py 时，PyQt5/AppKit 可能在打开脚本阶段抛 std::bad_alloc。
    通过 python -c + runpy 启动可以绕过；Windows/其他平台不受影响。
    """
    if sys.platform != "darwin" or os.environ.get("DAY10_MACOS_RELAUNCHED") == "1":
        return
    import subprocess
    script = os.path.abspath(__file__)
    runner = "import runpy; runpy.run_path(%r, run_name='__main__')" % script
    env = os.environ.copy()
    env["DAY10_MACOS_RELAUNCHED"] = "1"
    subprocess.run([sys.executable, "-c", runner] + sys.argv[1:], env=env, cwd=os.getcwd())
    raise SystemExit(0)


if __name__ == "__main__":
    _relaunch_on_macos_if_needed()
    app = QApplication(sys.argv)
    car_ip = None
    if "--ip" in sys.argv:
        i = sys.argv.index("--ip")
        if i + 1 < len(sys.argv):
            car_ip = sys.argv[i + 1]
    window = MainWindow(car_ip)
    window.show()
    sys.exit(app.exec_())
