idf_component_register(
    SRCS "hello_world_main.c"      # 指定需要编译的源文件
    PRIV_REQUIRES esp_driver_gpio  # 引入GPIO驱动组件，用于控制闪光灯
    INCLUDE_DIRS ""                # 不添加额外的头文件查找目录
)
