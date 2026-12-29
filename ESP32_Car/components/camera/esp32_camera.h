#ifndef ESP32_CAMERA_H
#define ESP32_CAMERA_H

#include "esp_err.h"//提供esp_err_t类型，用于表示函数执行成功或失败
#include "esp_camera.h"//引入摄像头驱动，提供摄像头操作函数和图像数据类型

//初始化摄像头，使摄像头具备采集图像的能力，返回初始化结果
esp_err_t esp32_camera_init(); //初始化摄像头
//关闭摄像头，释放摄像头占用的资源，返回关闭结果
esp_err_t esp32_camera_deinit();//关闭摄像头
//获取一帧图像，通过frame传出图像指针，返回获取结果
esp_err_t esp32_camera_get_frame(camera_fb_t ** frame);//获取图像
//图像使用结束后，把图像缓冲区归还给摄像头驱动，方便下次使用
void esp32_camera_release_frame(camera_fb_t * frame);//归还图像

#endif // ESP32_CAMERA_H