import socket  # 导入UDP通信模块
import cv2  # 导入图像解码和显示模块
import numpy as np  # 导入数组处理模块

# 本地 sample.jpeg 的读取和显示测试已停用（保留原注释，不参与运行）
# from pathlib import Path
# path = Path(__file__).with_name("sample.jpeg")
# image = cv2.imread(str(path))
# if image is None:
#     raise SystemExit("图像读取失败")
# print(image.shape)
# cv2.imshow("UDP image", image)
# cv2.waitKey(0)
# cv2.destroyAllWindows()

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)  # 创建IPv4 UDP接口
sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 65536)  # 请求设置系统接收缓冲区
sock.bind(("0.0.0.0", 9998))  # 监听电脑所有IPv4网卡的9998端口
sock.settimeout(10)  # 每次最多等待10秒
print("Listening UDP 9998")  # 提示监听成功
try:  # 开始接收数据
    while True:  # 等待一帧有效图像
        data, addr = sock.recvfrom(65536)  # 读取一个UDP数据报及来源地址
        if data == b"hello":  # 判断是否为网络预热消息
            print("收到网络预热消息")  # 输出预热提示
            continue
        if not data:  # 判断是否为空数据报
            continue
        print(addr, len(data))  # 输出来源及实际字节数
        #break  # 收到一份非空数据后结束接收
        # data是JPEG图像格式：b"\xff\xd8"开头，b"\xff\xd9"结尾
        if not (data.startswith(b"\xff\xd8") and data.endswith(b"\xff\xd9")):
            print("JPEG数据标记不完整")
            continue
        nparr = np.frombuffer(data, np.uint8)  # 将字节数据解释为无符号8位数组
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)  # 将JPEG解码为BGR图像
        if img is None:  # 判断解码是否失败
            print("Decode failed", len(data))
            continue  # 等待下一份数据
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)  # 转为后续界面使用的RGB图像
        print("图像尺寸:", img_rgb.shape)  # 输出高度、宽度、通道数
        cv2.namedWindow("ESP32 Camera", cv2.WINDOW_AUTOSIZE)  # 成功解码后创建原尺寸窗口
        cv2.imshow("ESP32 Camera", img)  # 使用BGR图像显示正确颜色
        cv2.waitKey(0)  # 等待按键后结束单帧测试
        break  # 完成一帧显示后退出循环
except socket.timeout:  # 等待超时
    print("接收超时")  # 提示未收到数据
finally:  # 退出时释放资源
    sock.close()  # 关闭Socket并释放9998端口
    cv2.destroyAllWindows()  # 关闭所有图像窗口
