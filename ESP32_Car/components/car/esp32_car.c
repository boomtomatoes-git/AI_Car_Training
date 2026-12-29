#include "esp32_car.h"
#include "driver/gpio.h"
#include "esp_log.h"
#include <ctype.h>

static const char *TAG = "Car";
#define GPIO_IN1 GPIO_NUM_2
#define GPIO_IN2 GPIO_NUM_14
#define GPIO_IN3 GPIO_NUM_15
#define GPIO_IN4 GPIO_NUM_13

void CarInit()
{
    gpio_config_t io = {
        // 要配置的引脚
        .pin_bit_mask = (1ULL << GPIO_IN1) | (1ULL << GPIO_IN2)
         | (1ULL << GPIO_IN3) | (1ULL << GPIO_IN4),
        .mode = GPIO_MODE_OUTPUT,
        .pull_up_en = GPIO_PULLUP_DISABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_DISABLE
    };

    esp_err_t err = gpio_config(&io);
    if (err != ESP_OK)
    {
        ESP_LOGE(TAG, "GPIO CONFIG FAILED");
        return;
    }

    gpio_set_level(GPIO_IN1, 0);
    gpio_set_level(GPIO_IN2, 0);
    gpio_set_level(GPIO_IN3, 0);
    gpio_set_level(GPIO_IN4, 0);

    ESP_LOGI(TAG, "Car GPIO init success");
}

void WheelAct(int IN1, int IN2, int IN3, int IN4)
{
    // 设置左边 / 右边
    gpio_set_level(GPIO_IN1, IN1);
    gpio_set_level(GPIO_IN2, IN2);

    // 设置右边 / 左边
    gpio_set_level(GPIO_IN3, IN3);
    gpio_set_level(GPIO_IN4, IN4);
}

void CarMove(char cmd)
{
    char upper_cmd = toupper((unsigned char)cmd);
    switch (upper_cmd)
    {
    case 'F':
        WheelAct(0, 1, 0, 1);
        ESP_LOGI(TAG, "前进");
        break;
    case 'B':
        WheelAct(1, 0, 1, 0);
        ESP_LOGI(TAG, "后退");
        break;
    case 'L':
        WheelAct(0, 1, 1, 0);
        ESP_LOGI(TAG, "左转");
        break;
    case 'R':
        WheelAct(1, 0, 0, 1);
        ESP_LOGI(TAG, "右转");
        break;
    case 'S':
        WheelAct(0, 0, 0, 0);
        // ESP_LOGI(TAG, "停止");
        break;
    default:
        ESP_LOGE(TAG, "Invalid command: %c", cmd);
        break;
    }
}
