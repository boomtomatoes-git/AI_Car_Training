import cv2  # 导入图像处理模块
import numpy as np  # 导入NumPy数组处理模块
import socket  # 导入UDP网络通信模块
# from pathlib import Path  # 导入文件路径工具（本地图片测试已停用）

# 本地图片读取和显示测试已停用（保留原代码，不参与运行）
# path = Path(__file__).with_name("sample.jpeg")  # 获取脚本同目录图像路径
# image = cv2.imread(str(path))  # 读取本地彩色图片
# if image is None:
#     raise SystemExit("图像读取失败")
# print(image.shape)  # 输出高度、宽度以及通道数
# cv2.imshow("UDP image", image)  # 按原尺寸显示图片
# cv2.waitKey(0)  # 等待键盘按键
# cv2.destroyAllWindows()  # 关闭图像窗口

# 监听UDP端口并接收单帧数据（端口沿用之前的9998）
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)  # 创建IPv4 UDP Socket
sock.bind(("0.0.0.0", 9998))  # 监听电脑所有网卡的9998端口
sock.settimeout(0.5)  # 设置接收超时，便于按Ctrl+C退出
print("Listening UDP 9998")

try:
    while True:
        try:
            data, addr = sock.recvfrom(65535)  # 接收一个UDP数据报
        except socket.timeout:
            continue

        if data == b"hello" or len(data) == 0:  # 跳过预热消息和空包
            continue

        image = cv2.imdecode(np.frombuffer(data, dtype=np.uint8), cv2.IMREAD_COLOR)
        if image is None:  # 解码失败则继续等下一帧
            print("Decode failed", len(data))
            continue

        print(addr, image.shape, len(data))  # 输出来源、图像尺寸及字节数
        cv2.imshow("ESP32 Camera", image)  # 显示接收到的单帧图像
        cv2.waitKey(0)  # 按任意键结束
        break
finally:
    sock.close()  # 释放9998端口
    cv2.destroyAllWindows()  # 关闭所有OpenCV窗口
