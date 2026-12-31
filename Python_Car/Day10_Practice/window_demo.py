import sys  # 导入Python内置的sys模块，用于获取启动参数和退出程序
from PyQt5.QtWidgets import QApplication, QWidget  # 导入应用程序类和基础窗口类

app = QApplication(sys.argv)  # 创建应用程序对象，用于管理整个图形界面程序
window = QWidget()  # 创建一个空白窗口对象
window.setWindowTitle("第一个PyQt5窗口")  # 设置窗口标题文字
window.resize(400, 240)  # 设置窗口的宽度400，高度240
window.show()  # 将窗口显示在屏幕上
# app.exec_(): 用于启动事件循环
sys.exit(app.exec_())  # 启动事件循环，窗口关闭后将退出状态返回给系统

# 步骤：创建应用程序对象-->创建窗口对象-->设置窗口标题和大小-->显示窗口-->启动事件循环-->事件循环结束，退出程序
