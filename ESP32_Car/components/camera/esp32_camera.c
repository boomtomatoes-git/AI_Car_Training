#include "esp32_camera.h"
#include "esp_log.h" // 提供日志输出接口
static const char *TAG = "camera"; // 设置摄像头日志标识
static sensor_t *sensor = NULL; // 保存传感器操作接口，初始为空

// 开发板选择（选择当前小车的板型OV2640）
#define BOARD_ESP32CAM_AITHINKER 1 // 选择当前小车使用的板型配置
#ifdef BOARD_ESP32CAM_AITHINKER // 如果已经定义了该板型宏，则编译下面的引脚配置
#define CAM_PIN_PWDN 32 // 摄像头电源控制引脚为GPIO32
#define CAM_PIN_RESET -1 // -1表示不使用独立的摄像头复位引脚
#define CAM_PIN_XCLK 0 // 使用GPIO0向摄像头提供工作时钟信号
#define CAM_PIN_SIOD 26 // 参数通信数据引脚
#define CAM_PIN_SIOC 27 // 参数通信时钟引脚
#define CAM_PIN_D7 35 // 图像数据引脚D7
#define CAM_PIN_D6 34 // 图像数据引脚D6
#define CAM_PIN_D5 39 // 图像数据引脚D5
#define CAM_PIN_D4 36 // 图像数据引脚D4
#define CAM_PIN_D3 21 // 图像数据引脚D3
#define CAM_PIN_D2 19 // 图像数据引脚D2
#define CAM_PIN_D1 18 // 图像数据引脚D1
#define CAM_PIN_D0 5 // 图像数据引脚D0
#define CAM_PIN_VSYNC 25 // 帧同步引脚
#define CAM_PIN_HREF 23 // 行有效信号引脚
#define CAM_PIN_PCLK 22 // 像素时钟引脚
#endif // 结束条件编译

// 初始化摄像头，返回状态
esp_err_t esp32_camera_init() 
{ 
    // 创建驱动配置变量
    camera_config_t native_config = {
        .pin_pwdn = CAM_PIN_PWDN,       // 电源控制引脚，编号为32
        .pin_reset = CAM_PIN_RESET,     // 取值为-1，不使用独立复位引脚
        .pin_xclk = CAM_PIN_XCLK,       // 外部时钟引脚，编号为0
        .pin_sccb_sda = CAM_PIN_SIOD,   // 使用上方定义的原板引脚
        .pin_sccb_scl = CAM_PIN_SIOC,   // 使用上方定义的原板引脚
        .pin_d7 = CAM_PIN_D7,           // 使用上方定义的原板引脚
        .pin_d6 = CAM_PIN_D6,           // 使用上方定义的原板引脚
        .pin_d5 = CAM_PIN_D5,           // 使用上方定义的原板引脚
        .pin_d4 = CAM_PIN_D4,           // 使用上方定义的原板引脚
        .pin_d3 = CAM_PIN_D3,           // 使用上方定义的原板引脚
        .pin_d2 = CAM_PIN_D2,           // 使用上方定义的原板引脚
        .pin_d1 = CAM_PIN_D1,           // 使用上方定义的原板引脚
        .pin_d0 = CAM_PIN_D0,           // 使用上方定义的原板引脚
        .pin_vsync = CAM_PIN_VSYNC,     // 使用上方定义的原板引脚
        .pin_href = CAM_PIN_HREF,       // 使用上方定义的原板引脚
        .pin_pclk = CAM_PIN_PCLK,       // 使用上方定义的原板引脚
        .pixel_format = PIXFORMAT_JPEG, // 设置摄像头输出JPEG格式的图片，减少传输数据量
        .frame_size = FRAMESIZE_QVGA,   // QVGA(320x240)适合实时传输
        .xclk_freq_hz = 15000000,       // 摄像头输入时钟为15 MHz
        .ledc_channel = LEDC_CHANNEL_0, // 使用ESP32的LEDC通道0输出摄像头所需的时钟信号
        .ledc_timer = LEDC_TIMER_0,     // 指定LEDC定时器
        .jpeg_quality = 10,             // JPEG质量参数，数值越小通常质量越高
        .fb_count = 3, // 准备3块内存空间，用于临时存放摄像头拍摄的图片
        .fb_location = CAMERA_FB_IN_PSRAM, // 将图像缓冲区分配在PSRAM扩展内存中
        .grab_mode = CAMERA_GRAB_WHEN_EMPTY,  // 有空闲的图像缓冲区时才存入新的图像
    };

    esp_err_t err = esp_camera_init(&native_config); // 启动摄像头驱动并保存结果
    if (err != ESP_OK) // 判断操作是否失败
    { 
        ESP_LOGE(TAG, "摄像头初始化失败: %s", esp_err_to_name(err)); // 输出摄像头执行结果日志
        return err; // 将执行结果返回调用者
    }

    sensor = esp_camera_sensor_get(); // 获取传感器配置接口
    if (sensor == NULL) // 判断传感器接口是否获取失败
    { 
        ESP_LOGE(TAG, "获取摄像头传感器失败"); // 输出摄像头执行结果日志
        esp_camera_deinit(); // 初始化不完整时释放驱动
        return ESP_FAIL; // 返回通用失败状态
    } 
    sensor->set_exposure_ctrl(sensor, 1); // 开启自动曝光（1=开，0=关）
    sensor->set_whitebal(sensor, 1);      // 开启自动白平衡（让白色在不同光线下都显白）
    sensor->set_awb_gain(sensor, 1);      // 开启AWB增益自动校准
    sensor->set_gain_ctrl(sensor, 1);     // 开启自动增益（光线暗时自动提亮）
    sensor->set_agc_gain(sensor, 4);      // 设置手动增益参数，实际效果由驱动决定
    sensor->set_contrast(sensor, 2);      // 对比度（-2~2，默认0，2 更清晰）
    sensor->set_saturation(sensor, 1); // 饱和度（-2~2，默认0，1 颜色更鲜艳）
    sensor->set_sharpness(sensor, 1); // 锐度（-2~2，1 提升细节不模糊）
    sensor->set_vflip(sensor, 0); // 关闭垂直翻转（修正画面上下颠倒）
    sensor->set_hmirror(sensor, 1); // 开启水平镜像（修正画面左右颠倒）

    ESP_LOGI(TAG, "摄像头初始化成功"); // 输出摄像头执行结果日志
    return ESP_OK; // 返回成功状态
} 

esp_err_t esp32_camera_deinit()
{
    /* TODO：课堂实现摄像头反初始化逻辑 */
    return ESP_OK;
}

// 获取一帧；frame是调用者帧指针变量的地址
esp_err_t esp32_camera_get_frame(camera_fb_t **frame)
{ 
    if (!frame) // 没有提供接收帧指针的地址
    { 
        return ESP_ERR_INVALID_ARG; // 报告参数错误
    } 
    // 调用摄像头驱动函数获取一帧图像
    // 将获取到的图像帧地址保存到调用者的指针变量中
    *frame = esp_camera_fb_get(); 
    if (!*frame) // 判断是否未取得图像
    { // 错误分支
        ESP_LOGE(TAG, "获取图像帧失败"); // 输出错误日志
        return ESP_FAIL; // 报告失败
    } // 分支结束
    return ESP_OK; // 成功获取图像
} 

void esp32_camera_release_frame(camera_fb_t *frame)
{ 
    if (frame) // 仅在指针有效时归还
    { 
        esp_camera_fb_return(frame); // 把帧缓冲区交还驱动
    } 
} 
