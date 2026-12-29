idf_component_register(
    SRCS "esp32_udp.c" "esp32_wifi.c"
    INCLUDE_DIRS "."
    REQUIRES esp_wifi nvs_flash
)

