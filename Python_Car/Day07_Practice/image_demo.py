import cv2  # 导入图像处理模块
from pathlib import Path  # 导入文件路径工具

path = Path(__file__).with_name("sample.jpeg")  # 获取脚本同目录图片路径
image = cv2.imread(str(path))  # 读取本地彩色图片
if image is None:  # 判断是否读取失败
    raise SystemExit("图片读取失败")  # 输出提示并结束程序
print(image.shape)  # 输出高度、宽度及通道数
rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)  # 将 BGR 转换为 RGB
print("BGR:", image[0, 0], "RGB:", rgb[0, 0])  # 比较左上角像素的通道顺序
cv2.imwrite(str(path.with_name("sample_copy.jpeg")), image)  # 将 BGR 图像保存为新图片
cv2.imshow("Local Image", image)  # 按原始尺寸显示图片
cv2.waitKey(0)  # 等待键盘按键
cv2.destroyAllWindows()  # 关闭图像窗口
