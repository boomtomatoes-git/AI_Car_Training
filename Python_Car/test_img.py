import time  # 导入时间模块
from cartask import CarImg  # 导入接收类

car = CarImg()  # 创建接收对象
print(car.get_image())  # 未启动时应返回 None
car.start_recv(9998)  # 启动接收
try:  # 执行有限次数测试
    for i in range(10):  # 最多检查十次
        img = car.get_image()  # 获取最新图像副本
        if img is not None:  # 判断是否已有有效帧
            print("图像尺寸:", img.shape)  # 输出图像尺寸
            with car.image_lock:  # 测试时锁定缓存避免同时更新
                print("独立副本:", img is not car.latest_image)  # 检查对象不同
        time.sleep(1)  # 等待一秒
finally:  # 测试结束
    car.is_receiving = False  # 临时停止标志
    if car.socket:  # 判断接口是否存在
        car.socket.close()  # 临时关闭接口
