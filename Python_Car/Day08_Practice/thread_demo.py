import threading  # 导入线程模块
import time  # 导入时间模块


def worker():  # 定义后台线程执行的函数
    for i in range(3):  # 后台循环三次
        print("后台接收 ", i)  # 模拟接收工作
        time.sleep(0.5)  # 暂停半秒


thread = threading.Thread(target=worker)  # 创建线程对象，指定线程需要执行的函数
thread.daemon = True  # 该线程设置为守护线程
thread.start()  # 启动后台线程
for i in range(3):  # 主线程循环三次
    print("主线程 ", i)  # 模拟界面或控制工作
    time.sleep(0.5)  # 暂停半秒
thread.join()  # 等待后台线程结束
