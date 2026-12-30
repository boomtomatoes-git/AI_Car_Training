# -*- coding: utf-8 -*-
"""Day06 课堂练习：CarCmdDemo 类与对象（依据课堂笔记整理）"""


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


car_a = CarCmdDemo("192.168.137.150")  # 创建对象 A
car_b = CarCmdDemo("192.168.137.151")  # 创建对象 B
car_a.send_cmd("F")  # 模拟对象 A 前进
car_b.send_cmd("S")  # 模拟对象 B 停止
print(car_a.send_cmd("X"))  # 验证无效指令返回 False
