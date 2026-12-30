# -*- coding: utf-8 -*-
"""Day06 课堂练习：对象组合与委托调用（依据课堂笔记整理）"""


class CarCmdDemo:  # 定义模拟指令类
    def __init__(self, ip, port=9999):  # 初始化地址和端口
        self.ip = ip  # 保存当前对象的地址
        self.port = port  # 保存当前对象的端口

    def send_cmd(self, cmd):  # 接收指令，仅模拟发送
        if cmd not in ("F", "B", "L", "R", "S"):  # 校验
            return False  # 无效指令返回失败
        data = cmd.encode("utf-8")  # 转换为字节
        print(self.ip, self.port, data)  # 模拟输出，不联网
        return True  # 返回模拟处理成功


class TaskDemo:  # 定义模拟总控对象
    def __init__(self, car_cmd):  # 接收已有指令对象
        self.car_cmd = car_cmd  # 保存对象引用

    def send_car_cmd(self, cmd):  # 提供统一指令入口
        self.car_cmd.send_cmd(cmd)  # 委托指令对象处理


cmd = CarCmdDemo("192.168.137.150")  # 创建指令对象
task = TaskDemo(cmd)  # 将指令对象传给总控对象
task.send_car_cmd("F")  # 通过总控模拟前进
task.send_car_cmd("S")  # 通过总控模拟停止
