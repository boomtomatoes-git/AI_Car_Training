import sys  # 获取当前解释器信息
import cv2  # 导入OpenCV
import numpy as np  # 导入NumPy
import PIL  # 导入Pillow
from PyQt5.QtCore import PYQT_VERSION_STR  # 获取PyQt版本
print(sys.executable)  # 确认使用项目虚拟环境
print("OpenCV:", cv2.__version__)  # 输出OpenCV版本
print("NumPy:", np.__version__)  # 输出NumPy版本
print("Pillow:", PIL.__version__)  # 输出Pillow版本
print("PyQt5:", PYQT_VERSION_STR)  # 输出PyQt5版本
