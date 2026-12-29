import socket  # 导入UDP网络通信模块
import cv2  # 导入OpenCV图像解码和显示模块
import numpy as np  # 导入NumPy数组处理模块

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)  # 创建IPv4 UDP Socket
sock.bind(("0.0.0.0", 9998))  # 监听电脑所有网卡的9998端口
sock.settimeout(0.1)  # 设置接收超时时间为0.1秒

window_created = False  # 记录图像窗口是否已经创建，初始为False

print("Listening UDP 9998")  # 输出监听成功提示

try:  # 开始接收数据，并确保退出时释放资源

    while True:  # 持续等待小车发送数据

        try:  # 尝试接收一个UDP数据报

            data, addr = sock.recvfrom(65535)  # 接收数据及发送方地址

        except socket.timeout:  # 本次等待超时，没有收到数据

            # 只有窗口已经创建，才需要处理窗口事件和键盘操作
            if window_created and cv2.waitKey(1) == 27:

                break  # 按下ESC键时退出循环

            continue  # 继续等待数据

        if data == b"hello":  # 判断是否为网络预热消息

            print("收到网络预热消息")  # 输出预热消息接收提示

            continue  # 跳过预热消息，不进行图像解码

        if len(data) == 0:  # 判断是否收到空数据报

            continue  # 跳过空数据，避免解码异常

        # 将接收到的二进制数据转换为NumPy数组
        image_array = np.frombuffer(data, dtype=np.uint8)

        # 将JPEG压缩数据解码为彩色图像
        image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

        if image is None:  # 判断图像解码是否失败

            print("Decode failed", len(data))  # 输出解码失败信息

            continue  # 跳过当前数据，继续接收

        # 第一次成功解码图像时创建窗口
        if not window_created:

            # 创建窗口，显示区域自动匹配图像原始尺寸
            cv2.namedWindow("ESP32 Camera", cv2.WINDOW_AUTOSIZE)

            # 设置窗口位置，距离屏幕左侧和顶部各100像素
            cv2.moveWindow("ESP32 Camera", 100, 100)

            # 设置窗口置顶，避免被VS Code遮挡
            cv2.setWindowProperty("ESP32 Camera", cv2.WND_PROP_TOPMOST, 1)

            window_created = True  # 标记窗口已经创建，避免重复创建

            print("图像窗口创建完成")  # 输出窗口创建成功提示

        print(addr, image.shape, len(data))  # 输出来源、图像尺寸及字节数

        cv2.imshow("ESP32 Camera", image)  # 按照原始尺寸显示摄像头图像

        if cv2.waitKey(1) == 27:  # 刷新窗口并判断是否按下ESC键

            break  # 退出接收循环

except KeyboardInterrupt:  # 捕获Ctrl+C手动中断操作

    print("接收程序已停止")  # 输出程序停止提示

finally:  # 程序退出时释放资源

    sock.close()  # 关闭UDP Socket，释放9998端口

    cv2.destroyAllWindows()  # 关闭所有OpenCV图像窗口