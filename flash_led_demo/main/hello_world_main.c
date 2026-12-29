#include <stdio.h>  // 提供printf函数，用于输出运行日志
#include "esp_err.h"  // 提供ESP_ERROR_CHECK错误检查功能
#include "driver/gpio.h"  // 提供GPIO控制函数
#include "freertos/FreeRTOS.h"  // 提供FreeRTOS基础定义及时间转换宏
#include "freertos/task.h"  // 提供vTaskDelay任务延时函数

#define FLASH_GPIO GPIO_NUM_4  // 指定闪光灯使用GPIO4

// 初始化闪光灯，无参数、无返回值
static void init_flash_led(void)
{
    // 恢复GPIO4的默认配置
    ESP_ERROR_CHECK(gpio_reset_pin(FLASH_GPIO));

    // 将GPIO4设置为输出模式
    ESP_ERROR_CHECK(gpio_set_direction(FLASH_GPIO, GPIO_MODE_OUTPUT));

    // 让GPIO4输出0，使闪光灯初始处于熄灭状态
    ESP_ERROR_CHECK(gpio_set_level(FLASH_GPIO, 0));
}

static void set_flash_led(int level)  // 接收0或1，用于控制闪光灯
{
    ESP_ERROR_CHECK(gpio_set_level(FLASH_GPIO, level));  // 根据传入的参数控制GPIO4输出电平
}

void app_main(void)  // ESP-IDF应用程序入口，系统启动后自动执行
{
    init_flash_led();  // 初始化闪光灯，只执行一次
    int count = 0;  // 记录已经完成的闪烁次数，初始为0
    while (count < 5)  // 当闪烁次数不足5次时，继续执行循环
    {
        set_flash_led(1);  // 点亮闪光灯
        printf("Flash LED: ON\n");  // 输出点亮日志
        vTaskDelay(pdMS_TO_TICKS(5000));  // 保持点亮约0.5秒

        set_flash_led(0);  // 熄灭闪光灯
        printf("Flash LED: OFF\n");  // 输出熄灭日志
        vTaskDelay(pdMS_TO_TICKS(1000));  // 保持熄灭约1秒

        count++;  // 已完成的闪烁次数加1
    }

    printf("Flash test complete\n");  // 输出5次闪烁完成的提示
}
