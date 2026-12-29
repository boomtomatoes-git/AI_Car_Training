#ifndef ESP32_WIFI_H
#define ESP32_WIFI_H

#include <stdbool.h>

bool esp32_wifi_init_sta();
bool esp32_wifi_connect(const char *ssid, const char *password, int tryCount);

#endif // ESP32_WIFI_H