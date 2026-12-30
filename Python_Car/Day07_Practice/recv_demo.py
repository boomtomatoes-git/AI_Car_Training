import socket  # 导入 UDP 通信模块
import cv2  # 导入图像解码和显示模块
import numpy as np  # 导入数组处理模块

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)  # 创建 IPv4 UDP 接口
sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 65536)  # 请求设置系统接收缓冲区
sock.bind(("0.0.0.0", 9998))  # 监听电脑所有 IPv4 网卡的 9998 端口
sock.settimeout(10)  # 每次最多等待 10 秒
print("Listening UDP 9998")  # 提示监听成功
try:  # 开始接收数据
    while True:  # 等待一帧有效图像
        data, addr = sock.recvfrom(65536)  # 读取一个 UDP 数据报及来源地址
        if data == b"hello":  # 判断是否为网络预热消息
            print("收到网络预热消息")  # 输出预热提示
            continue  # 跳过非图像数据
        if not data:  # 判断是否为空数据报
            continue  # 跳过空数据
        print(addr, len(data))  # 输出来源及实际字节数
        if not (data.startswith(b"\xff\xd8") and data.endswith(b"\xff\xd9")):  # 检查 JPEG 首尾标记
            print("JPEG 数据标记不完整")  # 提示不是完整 JPEG
            continue  # 等待下一份数据
        nparr = np.frombuffer(data, np.uint8)  # 将字节数据解释为无符号 8 位数组
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)  # 将 JPEG 解码为 BGR 图像
        if img is None:  # 判断解码是否失败
            print("Decode failed", len(data))  # 输出失败信息
            continue  # 等待下一份数据
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)  # 转为后续界面使用的 RGB 图像
        print("图像尺寸:", img_rgb.shape)  # 输出高度、宽度、通道数
        cv2.namedWindow("ESP32 Camera", cv2.WINDOW_AUTOSIZE)  # 成功解码后才创建原尺寸窗口
        cv2.imshow("ESP32 Camera", img)  # 使用 BGR 图像显示正确颜色
        cv2.waitKey(0)  # 等待按键后结束单帧测试
        break  # 完成一帧显示后退出循环
except socket.timeout:  # 等待超时
    print("接收超时")  # 提示未收到数据
finally:  # 退出时释放资源
    sock.close()  # 关闭 Socket 并释放端口
    cv2.destroyAllWindows()  # 关闭所有图像窗口
