# -*- coding: utf-8 -*-
"""Day06 小车任务类练习：任务类持有指令对象并委托发送指令"""


class CarCmdDemo:  # 定义模拟指令类
    def __init__(self, ip, port=9999):  # 初始化地址和端口
        self.ip = ip  # 保存当前对象的地址
        self.port = port  # 保存当前对象的端口

    def send_cmd(self, cmd):  # 接收指令，仅模拟发送
        if cmd not in ("F", "B", "L", "R", "S"):  # 校验
            return False
        data = cmd.encode("utf-8")  # 转换为字节
        print(self.ip, self.port, data)  # 模拟输出，不联网
        return True


class CarTask:  # 小车任务类：统一组织运动动作
    def __init__(self, car_cmd):  # 接收已有指令对象
        self.car_cmd = car_cmd  # 保存对象引用

    def forward(self):
        return self.car_cmd.send_cmd("F")

    def backward(self):
        return self.car_cmd.send_cmd("B")

    def left(self):
        return self.car_cmd.send_cmd("L")

    def right(self):
        return self.car_cmd.send_cmd("R")

    def stop(self):
        return self.car_cmd.send_cmd("S")


if __name__ == "__main__":
    cmd = CarCmdDemo("192.168.137.150")
    task = CarTask(cmd)
    task.forward()
    task.stop()
