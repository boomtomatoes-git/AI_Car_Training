# AI_Car_Training

铜陵学院生产实习实训——ESP32-CAM 智能小车开发项目（Day01–Day10）。

项目由两部分并列组成：

- **ESP32_Car/**：ESP32-CAM 下位机固件（ESP-IDF / FreeRTOS）
- **Python_Car/**：PC 上位机程序（Python / OpenCV / NumPy / PyQt5 基础练习）

实现的功能包括：Wi-Fi 联网、UDP 运动控制、OV3660 摄像头图像采集、连续 JPEG 图传、OpenCV 图像解码、多线程接收与线程安全共享最新图像。

## 目录结构

```text
AI_Car_Training/
├── ESP32_Car/                     # ESP32 下位机工程（ESP-IDF）
│   ├── main/hello_world_main.c    # 主程序：Wi-Fi、摄像头、控制任务、图传任务
│   ├── components/
│   │   ├── car/                   # 小车引脚初始化与 CarMove()
│   │   ├── core/                  # esp32_wifi / esp32_udp 封装
│   │   ├── camera/                # esp32_camera 封装
│   │   └── esp32-camera/          # 摄像头驱动组件
│   ├── sdkconfig                  # ESP-IDF 工程配置
│   ├── CMakeLists.txt
│   └── README_课堂起始工程说明.txt
├── Python_Car/                    # PC 上位机工程
│   ├── Day05_Practice/            # 第5天：单线程图像接收练习
│   │   └── day05_receiver.py
│   ├── Day06_Practice/            # 第6天：函数、模块、类、对象组合
│   │   ├── utils.py
│   │   ├── module_demo.py
│   │   ├── class_demo.py
│   │   ├── compose_demo.py
│   │   └── cartask.py
│   ├── Day07_Practice/            # 第7天：OpenCV 与 UDP 单帧图像
│   │   ├── image_demo.py
│   │   ├── sample.jpeg
│   │   └── recv_demo.py
│   ├── Day08_Practice/            # 第8天：多线程基础
│   │   └── thread_demo.py
│   ├── Day09_Practice/            # 第9天：枚举与对象组合练习
│   │   ├── enum_demo.py
│   │   └── compose_demo.py
│   ├── Day10_Practice/            # 第10天：PyQt5 窗口与布局练习
│   │   ├── window_demo.py
│   │   ├── layout_demo.py
│   │   ├── inherit_demo.py
│   │   └── preview.png
│   ├── cartask.py                 # 核心：CarCmd 发送类 + CarImg 接收类
│   ├── carcontrol.py              # Day09 总控类：组合 CarCmd + CarImg
│   ├── command_forwarder.py       # Day09 指令转发、后台图像缓存
│   ├── main.py                    # Day10 主界面：AI智能小车控制平台
│   ├── test_cmd.py                # 运动控制指令测试入口
│   ├── test_img.py                # 后台图传与共享缓存测试入口
│   ├── test_task.py               # Day09 总控/转发测试入口
│   ├── test_day10.py              # Day10 主界面测试入口
│   ├── check_deps.py              # Python 依赖检查
│   └── requirements.txt
├── flash_led_demo/                # Day01 GPIO 闪光灯练习工程
├── AI_Car_Training.code-workspace # VS Code 多文件夹工作区
└── .vscode/                       # ESP-IDF 与 Python 解释器配置
```

## 开发环境

### 下位机

- ESP32-CAM（本项目实测为 ESP32-D0WD-V3 + OV3660 摄像头）
- ESP-IDF v5.5.4
- VS Code + ESP-IDF 插件
- USB 转串口驱动（CH340/CH341）
- macOS 串口示例：`/dev/cu.wchusbserial1120`；Windows 通常为 `COMx`

### 上位机

- Python 3.9+（课堂环境 3.9.13，本地验证环境 Python 3.15.3）
- 依赖见 `Python_Car/requirements.txt`：

```text
opencv-python>=4.8.0
numpy>=1.24.0
pillow>=9.5.0
pyqt5>=5.15.0
```

创建虚拟环境并安装依赖：

```bash
cd Python_Car
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python check_deps.py
```

`check_deps.py` 正常输出 OpenCV、NumPy、Pillow、PyQt5 版本即表示环境就绪。

## 通信协议与网络配置

| 项目 | 说明 |
|---|---|
| 传输协议 | UDP（IPv4） |
| 小车控制端口 | `9999` |
| 电脑图像接收端口 | `9998` |
| 运动指令 | `F` 前进、`B` 后退、`L` 左转、`R` 右转、`S` 停止（单字节 UTF-8） |
| 图传预热消息 | `hello`，上位机收到后跳过 |
| 图像格式 | JPEG，摄像头输出 QVGA `320×240` 左右，典型单帧约 6–8 KB |

电脑和小车必须连接同一个 2.4GHz 热点。

- 小车 IP：以串口日志中的 `Got ip:...` 为准（例如 `192.168.2.2` / `192.168.137.181`，不同热点网段会变化）。
- 电脑热点侧 IP：即 ESP32 端 `PC_IP`，不同平台可能为 `192.168.2.1`（macOS 热点）或 `192.168.137.1`（Windows 移动热点）。

### 下位机配置

打开 `ESP32_Car/main/hello_world_main.c`，运行前将以下两处改为本地环境：

```c
#define PC_IP "192.168.2.1"   // 改为电脑热点网卡的 IPv4 地址

esp32_wifi_connect("YOUR_WIFI_SSID", "YOUR_WIFI_PASSWORD", 3);
```

> 仓库中使用 `YOUR_WIFI_SSID` / `YOUR_WIFI_PASSWORD` 占位符，请勿把真实热点密码提交到 GitHub。

### 上位机配置

打开 `Python_Car/test_cmd.py`，将 IP 改为小车串口输出的实际地址：

```python
car.set_config("192.168.2.2", 9999)   # 以本次 Got ip 为准
```

## 编译、烧录与运行

### 1. 编译并烧录 ESP32 固件

在仓库根目录：

```bash
source /Users/boomtomato/.espressif/v5.5.4/esp-idf/export.sh
idf.py -C ESP32_Car set-target esp32     # 首次配置目标芯片
idf.py -C ESP32_Car build
idf.py -C ESP32_Car -p /dev/cu.wchusbserial1120 flash monitor
```

Windows 上将端口替换为对应 `COMx`。

串口监视器启动后可看到：

- `Camera init: OK`（OV3660 初始化成功）
- `ESP32_WIFI: Got ip:192.168.x.x`
- `CONTROL: ready: 9999`
- 持续输出 `STREAM: send requested: ...`（摄像头 JPEG 图传日志）

按 `Ctrl+]` 退出 ESP-IDF 监视器。

### 2. 运动控制测试

先确认小车已连网、串口显示 `CONTROL: ready: 9999`，并且**车轮架空**：

```bash
cd Python_Car
source .venv/bin/activate
python test_cmd.py
```

测试脚本会依次发送 `F/B/L/R`，每个动作后自动发送 `S` 停止，并在 `finally` 中再次发送 `S`、关闭 Socket。小车串口应出现类似：

```text
CONTROL: recv: F
Car: 前进
CONTROL: recv: S
```

若要执行长时间动作，可自行调用 `CarCmd.send_cmd("F")`，观察结束后务必发送 `send_cmd("S")`。

### 3. 单帧图像接收（Day07）

先启动电脑接收程序，再复位/触发小车图传：

```bash
cd Python_Car
python Day07_Practice/recv_demo.py
```

程序绑定 UDP `9998`，跳过 `hello` 与空包，检查 JPEG 首尾标记 `FFD8/FFD9`，用 `np.frombuffer()` + `cv2.imdecode()` 解码后显示一帧图像，按任意键关闭窗口。

也可以运行本地图片颜色通道练习：

```bash
python Day07_Practice/image_demo.py
```

### 4. 多线程图像接收与共享（Day08）

```bash
cd Python_Car
python test_img.py
```

程序验证：

- 未启动接收时 `get_image()` 返回 `None`
- 启动后台接收线程后每秒输出图像尺寸 `(240, 320, 3)`
- `独立副本: True`，说明 `get_image()` 返回的是有效帧副本
- 程序结束时置 `is_receiving = False` 并关闭 Socket

`Day08_Practice/thread_demo.py` 可单独运行，观察后台线程 `worker()` 与主线程交替输出。

### 5. Day09 总控与指令转发

```bash
cd Python_Car
python Day09_Practice/enum_demo.py
python Day09_Practice/compose_demo.py
# 修改 test_task.py 中的小车 IP 为 Got ip 后运行
python test_task.py
```

### 6. Day10 PyQt5 主界面

```bash
cd Python_Car
python main.py                    # 打开主界面（本地预览画面）
python main.py --ip 192.168.2.2   # 打开并连接小车
```

主界面包含顶部小车 IP 输入框与“连接设备”按钮、左侧“实时车载画面”区域和右侧“小车运动控制”区域。`Day10_Practice/window_demo.py`、`layout_demo.py`、`inherit_demo.py` 分别演示基础窗口、左右布局和继承 QWidget。

> macOS 上 PyQt5 直接运行脚本可能出现 `std::bad_alloc`，`main.py` 已加入自动改用 `python -c + runpy` 的兼容处理；Windows 无需处理。

### 7. Day06 基础练习

```bash
cd Python_Car/Day06_Practice
python module_demo.py      # 跨文件函数调用与异常处理
python class_demo.py       # CarCmdDemo 类与对象
python compose_demo.py     # 对象组合与委托调用
```

## 核心类说明

### `CarCmd`（`Python_Car/cartask.py`）

- `set_config(esp32_ip, cmd_port)`：保存小车 IP、端口并创建 UDP Socket
- `send_cmd(cmd)`：校验/转换字符串指令并通过 `sendto()` 发送字节数据
- 测试结束后由调用方执行 `car.socket.close()` 释放资源

### `CarImg`（`Python_Car/cartask.py`）

- `start_recv(img_port)`：创建 UDP Socket、设置接收缓冲区 `65536`、绑定端口并启动守护接收线程
- `_receive_loop()`：循环 `recvfrom(65536)` → `np.frombuffer()` → `cv2.imdecode()` → `BGR2RGB` → 加锁更新 `latest_image`
- `get_image()`：在 `image_lock` 锁内返回 `latest_image.copy()`，无图像时返回 `None`

## 实训内容索引

| 日期 | 内容 |
|---|---|
| Day01 | ESP32 开发环境、GPIO 闪光灯、ESP32_Car 工程搭建 |
| Day02 | Wi-Fi 事件、STA 初始化与热点连接 |
| Day03 | UDP Socket 初始化、发送、接收与关闭 |
| Day04 | OV3660 摄像头初始化、传感器设置、取帧与归还 |
| Day05 | FreeRTOS 多任务、小车运动控制任务、单帧图像发送 |
| Day06 | 连续图像发送、控制/图传任务整合、Python 虚拟环境与面向对象基础 |
| Day07（12-29 晚补做） | Python UDP 运动控制、OpenCV 图像读取、UDP 单帧接收与 JPEG 解码 |
| Day08（12-29 白天） | Python 多线程接收、持续解码、共享缓存、线程锁与独立副本 |
| Day09（12-30） | CarControl 总控类、MoveType 枚举、CommandForwarder 指令转发与后台图像缓存 |
| Day10（12-31） | PyQt5 前端窗口、QLabel/QPixmap 布局、AI智能小车控制平台主界面 |

## 常见问题

1. **串口无输出或 `Camera init: FAIL`**：检查 ESP32-CAM 供电、摄像头排线、PSRAM 配置和烧录端口。
2. **`Got ip` 与电脑不在同一网段**：确认小车连接的是电脑热点；在电脑网络设置中查看热点网卡 IPv4，同步修改 `PC_IP`。
3. **Python 发指令无反应**：确认 `test_cmd.py`/`test_img.py` 的 IP 与串口 `Got ip` 一致；确认 `9999`/`9998` 未被其他程序占用；Windows 防火墙放行 UDP `9998` 入站。
4. **看不到画面**：先运行接收程序再触发小车图传；确认没有同时运行 `day05_receiver.py`、`recv_demo.py` 等多个占用 `9998` 的程序。
5. **运动测试中画面或指令丢失**：UDP 不保证可靠传输，`CarImg` 只保留最新帧；测试运动指令时保持车轮架空，测试结束发送 `S` 并准备好断电措施。
6. **macOS 回环测试大包发送失败**：macOS 回环 UDP 单包上限较小（约 9216 字节），本地回环测试时使用较低 JPEG 质量；真实 ESP32 图传帧约 6–8 KB。

## 实机验证记录

2026-12-30 已完成实机验证（ESP32-D0WD-V3 + OV3660）：

- 摄像头初始化成功，Wi-Fi 连接热点成功
- UDP 图传 3 秒收到约 60 帧有效 JPEG
- `F/B/L/R/S` 指令均在 ESP32 串口回显 `CONTROL: recv: ...`，对应 `Car: 前进/后退/左转/右转`
- 测试结束发送 `S`，小车处于停止状态
