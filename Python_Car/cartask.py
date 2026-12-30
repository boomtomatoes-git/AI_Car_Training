import socket  # 导入 Python 自带的网络通信模块
import threading  # 导入线程模块
import cv2  # 导入 OpenCV 图像处理模块
import numpy as np  # 导入 NumPy 数组处理模块


class CarCmd:  # 定义控制指令发送类
    """控制指令发送模块"""

    def __init__(self):  # 创建对象时初始化属性
        self.socket = None  # 尚未创建通信接口
        self.esp32_ip = ""  # 初始没有小车 IP 地址
        self.cmd_port = 0  # 初始没有目标端口

    def set_config(self, esp32_ip, cmd_port):  # 接收小车地址和控制端口
        """设置 ESP32 的 IP 和端口"""
        self.esp32_ip = esp32_ip  # 保存目标 IP 地址
        self.cmd_port = cmd_port  # 保存目标端口
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)  # 创建 IPv4 UDP 接口

    def send_cmd(self, cmd):  # 接收需要发送的字符串指令
        """发送控制指令"""
        if not self.socket or not self.esp32_ip:  # 判断通信接口或地址是否未配置
            return  # 未配置时直接结束方法
        cmd_data = cmd.encode("utf-8")  # 将字符串转换为字节
        try:  # 尝试执行网络发送
            self.socket.sendto(cmd_data, (self.esp32_ip, self.cmd_port))  # 向目标发送字节数据
            print(f"发送指令:{cmd}到{self.esp32_ip}:{self.cmd_port}")  # 输出发送请求结果
        except Exception as e:  # 捕获发送过程中的异常
            print(f"发送指令失败:{e}")  # 输出异常原因


class CarImg:  # 定义小车图像接收类
    """小车图像接收模块"""

    def __init__(self):  # 创建对象时初始化接收状态
        self.socket = None  # 保存 UDP Socket 对象，初始还没有创建
        self.is_receiving = False  # 接收运行标志，初始不接收图像
        self.receive_thread = None  # 保存图像接收线程对象，初始还没有创建
        self.latest_image = None  # 初始还没有接收到有效图像
        self.image_lock = threading.Lock()  # 创建保护共享图像的互斥锁

    def start_recv(self, img_port):  # 启动后台图像接收
        """启动图像接收线程"""
        if self.is_receiving:  # 已启动时不重复创建线程
            return  # 结束当前方法
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)  # 创建 IPv4 UDP 接口
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 65536)  # 请求设置系统接收缓冲区
        try:  # 尝试执行可能失败的操作
            self.socket.bind(("0.0.0.0", img_port))  # 绑定电脑的图像接收端口
            self.is_receiving = True  # 标记开始接收
            self.receive_thread = threading.Thread(target=self._receive_loop)  # 创建线程，让新线程执行 _receive_loop 方法
            self.receive_thread.daemon = True  # 设置为守护线程
            self.receive_thread.start()  # 启动线程并执行入口方法
            print(f"图像接收启动，端口：{img_port}")  # 输出当前状态或异常信息
        except Exception as e:  # 捕获异常并保存异常对象
            print(f"绑定端口失败:{e}")  # 输出当前状态或异常信息

    def get_image(self):  # 获取最新图像副本
        """获取最新的图像"""
        with self.image_lock:  # 获取锁并在离开代码块时自动释放
            return self.latest_image.copy() if self.latest_image is not None else None  # 有图像则返回副本，否则返回 None

    def _receive_loop(self):  # 后台线程执行的接收循环
        """接收循环"""
        while self.is_receiving:  # 接收标志为真时持续循环
            try:  # 尝试执行可能失败的操作
                data, addr = self.socket.recvfrom(65536)  # 接收一个 UDP 数据报及发送方地址
                # 尝试解码图像
                try:  # 尝试执行可能失败的操作
                    nparr = np.frombuffer(data, np.uint8)  # 将字节数据表示为无符号 8 位整数数组
                    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)  # 将 JPEG 字节解码为 BGR 图像
                    if img is not None:  # 仅处理成功解码的图像
                        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)  # 将 BGR 转换为 RGB
                        with self.image_lock:  # 获取锁保护写入
                            self.latest_image = img_rgb  # 保存最新 RGB 图像
                except Exception as e:  # 捕获异常并保存异常对象
                    print(f"图像解码失败:{e}")  # 输出当前状态或异常信息
                    continue  # 跳过本轮并继续接收
            except socket.timeout:  # 捕获 Socket 超时异常
                continue  # 跳过本轮并继续接收
            except Exception as e:  # 捕获异常并保存异常对象
                if self.is_receiving:  # 非正常关闭
                    print(f"接收异常:{e}")  # 输出当前状态或异常信息
                break  # 退出接收循环
