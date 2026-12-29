#include "esp32_wifi.h"          // 当前Wi-Fi模块的公共接口
#include "freertos/FreeRTOS.h" // 事件组所需的FreeRTOS基础定义
#include "freertos/event_groups.h" // 提供EventGroupHandle_t句柄类型
#include "esp_netif.h" // 提供esp_netif_t网络接口类型
#include "esp_event.h" // 提供esp_event_handler_instance_t类型
#include <stdint.h>  // 提供int32_t类型，用于接收事件编号
#include "esp_log.h" // 提供ESP_LOGI日志输出函数
#include "esp_wifi.h"// 提供Wi-Fi事件定义和连接函数
#define WIFI_CONNECTED_BIT BIT0  // 第0位：已获取IP
#define WIFI_FAIL_BIT BIT1       // 第1位：重试耗尽

#include "esp_err.h"  //ESP_ERROR_CHECK和esp_err_t
#include "nvs_flash.h" //nvs初始化以及擦除接口

#include <stdio.h>
#include <string.h> // 提供字符串处理函数

static const char *TAG = "ESP32_WIFI"; // 本文件的日志标签
/*
 * 课堂初始工程说明：
 * 1. 本文件中的 Wi-Fi 模块实现已删除，留作课堂讲解与实现内容。
 * 2. 当前仅保留可编译的函数骨架，避免项目导入后因缺少接口而报错。
 * 3. 学生需要在课堂中逐步完成：
 *    - Wi-Fi 初始化
 *    - 事件回调处理
 *    - 连接指定热点
 *    - 连接结果判断
 */

typedef struct                      // 定义Wi-Fi状态结构体类型
{                               
    bool is_init;                   // 是否已完成Wi-Fi初始化
    EventGroupHandle_t event_group; // 事件组句柄
    esp_netif_t *netif;             // 指向STA网络接口
    int try_count;                  // 当前已发起的重试次数
    int try_count_max;              // 允许的最大重试次数，0为不限
    esp_event_handler_instance_t instance_any_id;   // Wi-Fi注册实例
    esp_event_handler_instance_t instance_got_ip;   // 获取IP注册实例
} 
esp32_wifi_sta_t;
static esp32_wifi_sta_t esp_wifi_sta = {}; //状态成员初始为0或者空指针
//系统在已注册的事件发生时调用本函数，无返回值
static void wifi_event_handler(
    void *arg, //注册时传入自定义参数
    esp_event_base_t event_base,//事件类别，例如wifi或者ip
    int32_t event_id,//
    void *event_data
)  
{
    //WIFI断开或者连接失败事件
    if(event_base==WIFI_EVENT && event_id==WIFI_EVENT_STA_DISCONNECTED){
        if(esp_wifi_sta.try_count_max == 0 || esp_wifi_sta.try_count < esp_wifi_sta.try_count_max){
            esp_wifi_connect();
            esp_wifi_sta.try_count++;
            ESP_LOGI(TAG, "Retrying to connect... (%d/%d)", // 日志格式
                esp_wifi_sta.try_count, esp_wifi_sta.try_count_max); // 输出当前重试次数和最大重试次数
        }else{//已经到达最大连接次数
            xEventGroupSetBits(esp_wifi_sta.event_group, WIFI_FAIL_BIT);
        }
    }
    else if(event_base==IP_EVENT && event_id==IP_EVENT_STA_GOT_IP)//获取到IP事件
    {
        ip_event_got_ip_t *event = (ip_event_got_ip_t*)event_data;//转换为ip数据指针
        //IPSTR:用于规定IPV4地址输出的格式 %d.%d.%d.%d                      192.168.137.20
        //IP2STR():用于将IPV4地址拆分为四个整数，分别提供给四个 %d
        ESP_LOGI(TAG,"Got ip:" IPSTR,IP2STR(&event->ip_info.ip));
        esp_wifi_sta.try_count = 0;//成功后重试的次数重置为0
        xEventGroupSetBits(esp_wifi_sta.event_group, WIFI_CONNECTED_BIT);
    
    }
}

bool esp32_wifi_init_sta()
{
    if(esp_wifi_sta.is_init) {
        
        return true; // 已经初始化，直接返回成功
    
    /* TODO：课堂实现 Wi-Fi STA 初始化逻辑 */
    
} esp_err_t ret = nvs_flash_init(); // 初始化NVS并保存执行结果
    if (ret == ESP_ERR_NVS_NO_FREE_PAGES || // 判断NVS是否没有可用的存储页
        ret == ESP_ERR_NVS_NEW_VERSION_FOUND) // 或NVS格式版本不匹配
    { // 需要重新建立NVS的分支
        ESP_ERROR_CHECK(nvs_flash_erase()); // 擦除NVS分区（会清除其中数据）
        ret = nvs_flash_init();  // 再次初始化NVS
    }                          
    ESP_ERROR_CHECK(ret);        // 检查NVS初始化结果

    //创建网络运行环境和事件组
    ESP_ERROR_CHECK(esp_netif_init()); // 初始化网络接口基础环境
    ESP_ERROR_CHECK(esp_event_loop_create_default()); // 创建默认事件循环
    esp_wifi_sta.event_group = xEventGroupCreate(); // 创建事件组并保存句柄

       //创建sta网络接口
    esp_wifi_sta.netif = esp_netif_create_default_wifi_sta(); // 创建STA网络接口，创建成功：返回有效的网络接口指针。创建失败：返回 NULL（空指针）。
    if (!esp_wifi_sta.netif) // 判断接口是否创建失败
    { // 创建失败分支开始
        ESP_LOGE(TAG, "Failed to create default Wi-Fi STA netif"); // 输出错误
        return false; // 向调用者报告初始化失败
    }

//初始化并启动Wi-Fi驱动
wifi_init_config_t cfg = WIFI_INIT_CONFIG_DEFAULT(); // 获取默认驱动配置
ESP_ERROR_CHECK(esp_wifi_init(&cfg)); // 使用cfg的地址初始化驱动
ESP_ERROR_CHECK(esp_wifi_set_mode(WIFI_MODE_STA)); // 设置为无线客户端模式
ESP_ERROR_CHECK(esp_wifi_start()); // 启动Wi-Fi驱动（此时尚未连接热点）
esp_wifi_sta.is_init = true; // 记录初始化已完成

return true;// 将初始化成功结果返回调用者
}

bool esp32_wifi_connect(const char *ssid, const char *password, int tryCount)
{
    printf("Connecting to Wi-Fi: %s\n", ssid); // 输出目标网络名称
    if (!esp_wifi_sta.is_init) // 尚未初始化则不能连接
    {
        return false; // 直接报告失败
    }
    esp_wifi_sta.try_count = 0; // 每次开始新的连接任务，都将当前重试次数重新设置为0
    esp_wifi_sta.try_count_max = tryCount; // 将调用者传入的最大重试次数保存到结构体中，供事件回调函数使用

    //事件注册
    // 注册Wi-Fi事件，发生事件时由系统调用wifi_event_handler
    ESP_ERROR_CHECK(esp_event_handler_instance_register( // 检查注册结果
        WIFI_EVENT, ESP_EVENT_ANY_ID, // Wi-Fi类别，所有事件
        &wifi_event_handler, NULL, // 回调函数地址；不传自定义参数
        &esp_wifi_sta.instance_any_id)); // 保存本次注册实例

    // 注册获取IP事件，获得IP时由同一个回调处理
    ESP_ERROR_CHECK(esp_event_handler_instance_register( // 检查注册结果
        IP_EVENT, IP_EVENT_STA_GOT_IP, // 只接收获取IP事件
        &wifi_event_handler, NULL, // 回调函数地址；不传自定义参数
        &esp_wifi_sta.instance_got_ip)); // 保存本次注册实例


        wifi_config_t wifi_config = {0}; // 将无线网络配置全部初始化为0
    strncpy((char *)wifi_config.sta.ssid, ssid, // 复制目标热点名称
        sizeof(wifi_config.sta.ssid)); // 限制复制长度为名称数组容量

    strncpy((char *)wifi_config.sta.password, password, // 复制目标热点密码
        sizeof(wifi_config.sta.password)); // 限制复制长度为密码数组容量

        //esp_wifi_set_config() 是 ESP-IDF 提供的函数，用于将 Wi-Fi 配置信息设置到指定的 Wi-Fi 接口中
        //WIFI_IF_STA : 无线客户端接口，用于连接其他热点
    ESP_ERROR_CHECK(esp_wifi_set_config(WIFI_IF_STA, &wifi_config)); // 应用STA配置
    ESP_ERROR_CHECK(esp_wifi_connect()); // 发起连接请求，不代表已获取IP
    ESP_LOGI(TAG, "Wi-Fi connect requested, waiting for result..."); // 等待结果日志

        //等待回调给出连接结果


            xEventGroupClearBits(esp_wifi_sta.event_group, // 清除事件组中的旧结果。假设上一次 Wi-Fi 连接成功，事件组中的成功位仍然为1
                             WIFI_CONNECTED_BIT | WIFI_FAIL_BIT); // 同时清除成功位和失败位
        EventBits_t bits = xEventGroupWaitBits( // 等待回调设置结果标志位
            esp_wifi_sta.event_group, // 要等待的事件组
            WIFI_CONNECTED_BIT | WIFI_FAIL_BIT, // 关注成功或失败任一位
            pdFALSE, // 等待结束后，不自动清除标志位
            pdFALSE, // 不要求两个标志位同时为1，任意一个为1即可结束等待
            portMAX_DELAY); // 限期等待，不主动设置等待超时时间
        ESP_LOGI(TAG, "Event group bits: 0x%x", bits); // 输出最终事件位
        /**
         * 就是检查 bits 中的第0位是否为1
         * bit          00000001
         * 成功标志位    00000001
         * 运行结果      00000001  运算结果为1，返回 true
         * 
         * bit          00000010
         * 成功标志位    00000001
         * 运行结果      00000000  运算结果为0，返回 false
         * */
        return (bits & WIFI_CONNECTED_BIT) ? true : false; // 成功位为1则返回true
}
