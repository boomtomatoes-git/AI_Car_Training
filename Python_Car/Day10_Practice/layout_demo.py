import sys
from pathlib import Path
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap
from PyQt5.QtWidgets import QApplication, QLabel, QWidget, QVBoxLayout, QHBoxLayout

app = QApplication(sys.argv)
window = QWidget()
window.setWindowTitle("左右布局案例")
window.resize(800, 500)
layout = QVBoxLayout(window)

# 3. 创建标题
title_lable = QLabel("图像布局练习")
title_lable.setAlignment(Qt.AlignCenter)
layout.addWidget(title_lable)

# 4. 创建水平布局
middle = QHBoxLayout()
image_lable = QLabel()  # 创建一个空白标签，用于显示图片
image_lable.setAlignment(Qt.AlignCenter)  # 让图片在标签内部水平和垂直居中

# 4. 查找并读取本地图片
path = Path(__file__).with_name("preview.png")  # 获取相对路径中的图片路径
pixmap = QPixmap(str(path))  # 将图片路径转为字符串，并根据路径读取图片数据

# 5. 判断图片是否读取成功
if pixmap.isNull():
    image_lable.setText("本地图片加载失败")
else:
    image_lable.setPixmap(pixmap.scaled(320, 180, Qt.KeepAspectRatio))

# 6. 设置左右两个区域的宽度比例
middle.addWidget(image_lable, 3)  # 将图片标签放在左侧，伸缩因子设置为3
middle.addWidget(QLabel("操作区"), 2)  # 将文字标签放在右侧，伸缩因子设置为2

# 7. 将左右排列的区域放在标题下方
layout.addLayout(middle, 1)  # 将水平布局加入垂直布局，占用剩余的高度

window.show()
sys.exit(app.exec_())
