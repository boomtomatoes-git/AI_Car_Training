# -*- coding: utf-8 -*-
"""Day09 总控/业务控制/指令转发测试入口。"""
import time
import cv2

from command_forwarder import CommandForwarder, MoveType

if __name__ == "__main__":
    forwarder = CommandForwarder("192.168.137.73")  # 改为串口 Got ip 的实际地址
    print("测试前进")
    forwarder.execute_command(MoveType.Forward)
    time.sleep(1)
    print("测试停止")
    forwarder.execute_command(MoveType.Stop)
    time.sleep(0.5)
    print("测试获取图像")
    for i in range(5):
        img = forwarder.get_image()
        if img is not None:
            print(f"获取图像:{img.shape}")
            cv2.imshow("Test", cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
            cv2.waitKey(1)
        time.sleep(0.5)
    cv2.destroyAllWindows()
    forwarder.stop()  # 通知图像更新线程退出，最多等待 1 秒
    forwarder.car_control.cleanup()  # 停止底层图像接收线程并关闭 Socket
