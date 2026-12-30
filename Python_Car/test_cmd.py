from cartask import CarCmd  # 导入正式指令类
import time  # 导入延时模块

car = CarCmd()  # 创建指令对象
car.set_config("192.168.137.53", 9999)  # 设置为小车实际 IP 及控制端口
try:  # 执行架空车轮测试
    for cmd in ("F", "B", "L", "R", "S"):  # 依次取出五种指令
        car.send_cmd(cmd)  # 发送当前指令
        time.sleep(0.3)  # 等待 0.3 秒观察车轮
        car.send_cmd("S")  # 每次动作后立即发送停止指令
        time.sleep(0.5)  # 等待 0.5 秒再测试下一动作
finally:  # 正常结束或中断时均尝试停止
    car.send_cmd("S")  # 再次发送停止指令
    car.socket.close()  # 关闭通信接口
