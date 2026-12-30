/*
 * 课堂初始工程说明：
 * 1. 本工程已删除以下下位机课堂实现内容：
 *    - Wi-Fi 模块代码封装
 *    - UDP 模块代码封装
 *    - 下位机接收指令
 *    - 摄像头模块代码封装
 *    - 下位机图像发送
 * 2. 删除后保留了接口声明和主工程结构，项目可以直接导入作为课堂起始工程。
 * 3. 上述功能需要在后续课堂中逐步补充实现。
 */

#include <stdio.h>
#include "esp32_car.h"
#include"esp32_wifi.h"
#include "esp32_udp.h"
#include "freertos/FreeRTOS.h"  // 提供FreeRTOS基础定义及时间转换宏
#include "freertos/task.h"  // 提供vTaskDelay任务延时函数

#include "esp32_camera.h" // 提供摄像头接口
#include "esp_log.h" // 提供ESP_LOGI/ESP_LOGE日志输出

//临时演示函数，放在app_main之前
// static void demo_callback(bool ok){ //模拟连接的结果
//     unsigned int bits = 0;//初始没有任何结果
//     if(ok) {//模拟连接成功
//         bits |= (1U << 0);
//     }else {
//         bits |= (1U << 1);
//     }
//     printf("bits=%u\n",bits);
// }
// /**
//  * 00000001  = ip地址获取成功
//  *
//  * 00000010  = 连接重试次数耗尽
//  *
//  * 1U : U 表示 unsigned 无符号，表示该整数常量为无符号整数类型
//  */

#if 0 // 旧摄像头单帧测试，已停用（保留原代码）
// 摄像头测试函数，无参数、无返回值
static void camera_test(void) 
{
    if (esp32_camera_init() != ESP_OK) // 检查摄像头初始化是否成功
    { 
        printf("Camera init: FAIL\n"); // 输出初始化失败
        return; // 不再采集图像
    }

    camera_fb_t *frame = NULL; // 定义帧指针，初始为空
    if (esp32_camera_get_frame(&frame) == ESP_OK) // 尝试取得一帧
    {
        printf("Frame: %ux%u, %u bytes\n", // 输出尺寸和字节数
               (unsigned)frame->width, (unsigned)frame->height, (unsigned)frame->len); // 读取帧信息
        esp32_camera_release_frame(frame); // 使用完成后归还图像
        frame = NULL; // 避免继续使用已经归还的指针
    }
    else // 采集失败时
    { // 失败分支
        printf("Frame capture: FAIL\n"); // 输出采集失败
    } // 判断结束
} 

#endif // 旧摄像头单帧测试结束

// 电脑热点网卡的IP（图像回传接收端），如果更换热点需要同步修改
#define PC_IP "192.168.2.1"
#define CONTROL_PORT 9999
#define VIDEO_PORT 9998

// 持续接收电脑控制指令的任务（UDP 9999）
void esp32_control_task(void *pvParameters)
{
    (void)pvParameters;
    int udp = esp32_udp_init(CONTROL_PORT);
    if (udp < 0)
    {
        ESP_LOGE("CONTROL", "udp init failed");
        vTaskDelete(NULL);
        return;
    }
    char recv_buf[64];
    ESP_LOGI("CONTROL", "ready: %d", CONTROL_PORT);
    while (1)
    {
        int len = esp32_udp_recv(udp, recv_buf, sizeof(recv_buf) - 1);
        if (len < 0)
        {
            CarMove('S');
            break;
        }
        if (len == 1)
        {
            recv_buf[len] = '\0';
            ESP_LOGI("CONTROL", "recv: %s", recv_buf);
            CarMove(recv_buf[0]);       // F/B/L/R 运动，S 停止（测试时车轮要架空）
        }
        vTaskDelay(pdMS_TO_TICKS(10));
    }
    esp32_udp_close(udp);
    vTaskDelete(NULL);
}

#if 0 // 旧图像回传任务，已由 esp32_stream_task 取代（保留原代码）
// 图像发送任务：每次取一帧JPEG，作为一个UDP数据报发到电脑的9998端口
void esp32_image_task(void *pvParameters)
{
    (void)pvParameters;
    int udp = esp32_udp_init(VIDEO_PORT);
    if (udp < 0)
    {
        ESP_LOGE("IMAGE", "udp init failed");
        vTaskDelete(NULL);
        return;
    }

    // 预热消息：电脑端day05_receiver.py识别到b"hello"后会忽略它
    const uint8_t hello[] = "hello";
    esp32_udp_send(udp, PC_IP, VIDEO_PORT, hello, sizeof(hello) - 1);
    ESP_LOGI("IMAGE", "streaming to %s:%d", PC_IP, VIDEO_PORT);

    while (1)
    {
        camera_fb_t *frame = NULL;
        if (esp32_camera_get_frame(&frame) == ESP_OK)
        {
            if (frame->len > 0)
            {
                esp32_udp_send(udp, PC_IP, VIDEO_PORT, frame->buf, (int)frame->len);
            }
            esp32_camera_release_frame(frame); // 发送完必须归还帧缓冲区
            frame = NULL;
        }
        else
        {
            ESP_LOGE("IMAGE", "get frame failed");
        }
        vTaskDelay(pdMS_TO_TICKS(100)); // 约10帧/秒
    }
}
#endif // 旧图像回传任务结束


// 图像发送任务（Day06 连续图像发送最终版本）
void esp32_stream_task(void *pvParameters)
{
    (void)pvParameters;
    vTaskDelay(pdMS_TO_TICKS(1000));       // 启动后等待约1秒
    int udp = esp32_udp_init(0);           // 由系统分配本地UDP端口
    if (udp < 0)
    {
        ESP_LOGE("STREAM", "udp init failed");
        vTaskDelete(NULL);
        return;
    }

    esp32_udp_send(udp, PC_IP, VIDEO_PORT, (const uint8_t *)"hello", 5); // 5字节预热消息
    vTaskDelay(pdMS_TO_TICKS(1000));       // 为首次网络通信预留1秒

    camera_fb_t *frame = NULL;
    while (1)
    {
        esp_err_t err = esp32_camera_get_frame(&frame);
        if (err != ESP_OK || frame == NULL)
        {
            ESP_LOGE("STREAM", "get frame failed");
            vTaskDelay(pdMS_TO_TICKS(10));
            continue;
        }
        if (frame->len <= 65507 && frame->len > 0)
        {
            esp32_udp_send(udp, PC_IP, VIDEO_PORT, frame->buf, (int)frame->len);
            ESP_LOGI("STREAM", "send requested: %u", (unsigned)frame->len);
        }
        else
        {
            ESP_LOGE("STREAM", "invalid JPEG length");
        }
        esp32_camera_release_frame(frame); // 无论发送成功与否都归还
        frame = NULL;
        vTaskDelay(pdMS_TO_TICKS(10));     // 让其他就绪任务获得运行机会
    }
}

void app_main(void)
{
    

    
    printf("ESP32 Car student start project\n");
    printf("TODO: 在课堂中逐步完成 Wi-Fi / UDP / Camera / 控制 / 图传 功能。\n");

    /* 保留已有小车基础模块初始化，便于后续课堂继续开发。 */
    CarInit();

    // camera_test(); // 旧摄像头单帧测试入口已停用（保留原调用）
    if (esp32_camera_init() != ESP_OK) // 检查摄像头初始化结果
    {
        printf("Camera init: FAIL\n");
        return; // 不启动图传
    }
    printf("Camera init: OK\n");

    //     if (esp32_wifi_init_sta())
    // { // 初始化成功才连接
    //     printf("Wi-Fi init: OK\n"); // 输出初始化成功
    //     bool ok = esp32_wifi_connect("YOUR_WIFI_SSID", "YOUR_WIFI_PASSWORD", 3); // 热点、密码、重试上限
    //     printf("Wi-Fi connect: %s\n", ok ? "OK" : "FAIL"); // 输出连接结果
    // }
    // else
    // { // 初始化失败，不调用连接函数
    //     printf("Wi-Fi init: FAIL\n"); // 输出失败日志
    // }




        // esp32_wifi_init_sta();//初始化wifi为sta模式
        // esp32_wifi_connect("YOUR_WIFI_SSID", "YOUR_WIFI_PASSWORD", 3);//热点、密码、做多重试3次

    if(!esp32_wifi_init_sta()){//检查WIFI初始化结果
        printf("WIFI init:FAIL\n");
        return;
    }
    if(!esp32_wifi_connect("YOUR_WIFI_SSID","YOUR_WIFI_PASSWORD",3)){//连接指定热点
        printf("WIFI connet:FAIL\n");
        return;
    }
    // 创建小车控制任务，分配 4096 字节栈空间，优先级 5
    if (xTaskCreate(esp32_control_task, "control_task", 4096, NULL, 5, NULL) != pdPASS)
    {
        printf("control_task create failed\n");
    }

    // 创建图像发送任务，分配 8192 字节栈空间，优先级 5
    if (xTaskCreate(esp32_stream_task, "stream_task", 8192, NULL, 5, NULL) != pdPASS)
    {
        printf("stream_task create failed\n");
    }





//       const uint8_t msg[] = "hello";//保存待发送的5个字符及结束符
//        esp32_udp_send(udp,"192.168.137.1",10001,msg,sizeof(msg)-1);//发送5字节，不发送结束符
//        printf("UDP sned called:hello\n");

    // void(*notify)(bool) = demo_callback;
    // notify(true); //模拟成功事件，预期bits=1
    // notify(false); //模拟失败事件，预期bits=2
}
