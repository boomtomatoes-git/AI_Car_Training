# -*- coding: utf-8 -*-
"""Day09 小车总控模块：用对象组合统一管理指令发送与图像接收。"""
from cartask import CarCmd, CarImg


class CarControl:
    """小车总控类，组合 CarCmd 和 CarImg。"""

    def __init__(self):
        self.car_cmd = CarCmd()  # 指令发送模块
        self.car_img = CarImg()  # 图像接收模块
        self.initialized = False

    def init(self, esp32_ip, cmd_port=9999, img_port=9998):
        """初始化 UDP 指令发送和图像接收。"""
        self.car_cmd.set_config(esp32_ip, cmd_port)
        self.car_img.start_recv(img_port)
        self.initialized = True

    def forward(self):
        """前进。"""
        self.car_cmd.send_cmd("F")

    def backward(self):
        """后退。"""
        self.car_cmd.send_cmd("B")

    def left(self):
        """左转。"""
        self.car_cmd.send_cmd("L")

    def right(self):
        """右转。"""
        self.car_cmd.send_cmd("R")

    def stop(self):
        """停止。"""
        self.car_cmd.send_cmd("S")

    def get_last_image(self):
        """获取最新一帧图像（没有图像时返回 None）。"""
        return self.car_img.get_image()

    def cleanup(self):
        """停止图像接收线程并关闭所有 Socket。"""
        self.car_img.is_receiving = False
        if self.car_img.socket is not None:
            try:
                self.car_img.socket.close()
            except OSError:
                pass
            self.car_img.socket = None
        if self.car_cmd.socket is not None:
            try:
                self.car_cmd.socket.close()
            except OSError:
                pass
            self.car_cmd.socket = None
        self.initialized = False
