# -*- coding: utf-8 -*-
"""Day09 指令转发模块：运动动作转发与后台图像缓存。"""
from enum import Enum
from carcontrol import CarControl
import threading
import time
import cv2


class MoveType(Enum):  # 定义小车运动类型枚举类，继承 Enum 类
    """移动类型"""
    Forward = 0      # 前进
    Backward = 1     # 后退
    TurnLeft = 2     # 左转
    TurnRight = 3    # 右转
    Stop = 4         # 停止
    NoneType = 5     # 当前没有新的运行指令需要处理


class CommandForwarder:  # 定义指令转发类，负责动作转发和图像缓存
    """指令转发器"""

    def __init__(self, esp32_ip):
        self.car_control = CarControl()
        self.latest_image = None
        self.image_lock = threading.Lock()  # 创建线程锁
        self.running = True  # 标记缓存线程继续运行
        self.car_control.init(esp32_ip)
        self.image_thread = threading.Thread(target=self._image_update_loop)
        self.image_thread.daemon = True  # 设置为守护线程
        self.image_thread.start()

    def _image_update_loop(self):
        """图像更新循环"""
        while self.running:
            try:
                img = self.car_control.get_last_image()
                if img is not None:
                    with self.image_lock:
                        self.latest_image = img.copy()
                time.sleep(0.033)
            except Exception as e:
                print(f"图像更新异常:{e}")
                time.sleep(0.1)

    def execute_command(self, move_type):
        """外部调用执行命令"""
        if move_type != MoveType.NoneType:
            self._execute_command(move_type)

    def _execute_command(self, move_type):
        """执行移动命令"""
        if move_type == MoveType.Forward:
            self.car_control.forward()
        elif move_type == MoveType.Backward:
            self.car_control.backward()
        elif move_type == MoveType.TurnLeft:
            self.car_control.left()
        elif move_type == MoveType.TurnRight:
            self.car_control.right()
        elif move_type == MoveType.Stop:
            self.car_control.stop()

    def get_image(self):
        """获取最新图像副本"""
        with self.image_lock:
            return self.latest_image.copy() if self.latest_image is not None else None

    def stop(self):
        """停止小车运动和图像缓存更新"""
        self.running = False
        self.car_control.stop()  # 发送停止指令
        self.image_thread.join(timeout=1.0)
