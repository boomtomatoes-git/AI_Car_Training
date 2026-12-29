#include "esp32_udp.h"
#include "esp_log.h" // 提供ESP_LOGE错误日志函数
#include <sys/socket.h> // 提供socket、bind及Socket相关类型
#include <arpa/inet.h>// 提供htons、htonl等地址转换接口
#include <unistd.h>// 提供close函数，绑定失败时释放Socket

static const char *TAG = "udp" ;//日志标签，用于识别UDP模块
/*
 * 课堂初始工程说明：
 * 1. 本文件中的 UDP 模块实现已删除，留作课堂讲解与实现内容。
 * 2. 当前仅保留可编译的函数骨架，避免项目导入后因缺少接口而报错。
 * 3. 学生需要在课堂中逐步完成：
 *    - UDP 初始化
 *    - UDP 数据发送
 *    - UDP 数据接收
 *    - Socket 关闭与资源释放
 */

int esp32_udp_init(int port) //port为本地端口   9999
{
    //AF_INET:表示使用IPV4地址,192.168.137.100，SOCK_DGRAM:数据报类型,UDP  0:使用默认的通讯协议(UDP协议)
    int sock = socket(AF_INET,SOCK_DGRAM,0);
    if(sock < 0){
        close(sock);
        ESP_LOGE(TAG,"failed to create socket");//输出错误
        return -1;
    }

//sockaddr_in:系统定义的IPV4地址结构体，用于保存地址类型、端口和IP
struct sockaddr_in addr =
{
    .sin_family = AF_INET,//指定IP地址类型为IPV4
    .sin_port = htons(port)//保存端口号，将端口号转换为网络字节序
};
addr.sin_addr.s_addr = htonl(INADDR_ANY);//监听所有本地IPV4地址

if(bind(sock,(struct sockaddr *)&addr,sizeof(addr)) < 0 ){
    close(sock);// 释放已创建的Socket
    ESP_LOGE(TAG,"faile to bind socket");// 输出绑定失败
    return -1; // 返回失败
}

    return sock; // 返回创建的Socket描述符
}

void esp32_udp_send(int sock, const char *ip, int port, const uint8_t *data, int len)
{
    if(sock < 0 || !ip || !data || len <= 0){//任一参数无效
        ESP_LOGE(TAG,"invalid parameters");//输出错误信息
        return;//结束方法，不发送
    }

    //设置UDP数据的接收方IP地址和端口号，并检查目标IP地址是否有效
    //定义目标地址结构体
    struct sockaddr_in addr =
    {
        .sin_family = AF_INET, // 目标地址类型使用IPv4
        .sin_port = htons(port) // 将目标端口转为网络字节序
    };
    //inet_pton():将字符串形式的IP地址转换为网络通信所需要的二进制格式
    //AF_INET:指定要转换的是IPV4地址   in:需要转换的IP地址字符串
    //& static inline int inet_pton(int af, const char *src, void *dst)
    if(inet_pton(AF_INET,ip,&addr.sin_addr) <= 0){
        ESP_LOGE(TAG,"invalid ip address");//输出IP地址错误日志
        return;//结束函数，不发送数据
    }
    int bytes = sendto(sock,data,len,0,(struct sockaddr *)&addr,sizeof(addr));
    if(bytes < 0){
        ESP_LOGE(TAG,"faild to send data");//输出发送错误日志
    }else if(bytes != len){//报告的发送长度与预期不同
        ESP_LOGE(TAG,"faild to send all data");//输出长度错误
    }
}

int esp32_udp_recv(int sock, char *data, int len)
{
    //recvfrom()是系统提供的网络数据接收函数，UDP通信中通常使用该函数接收数据
    //0:使用默认的接收方式  NULL:不保存发送方的IP地址和端口号    NULL:不保存发送方地址结构体的长度
    return recvfrom(sock,data,len,0,NULL,NULL);//接收数据，不记录发送方
}

// 释放指定Socket；本函数无返回值
void esp32_udp_close(int sock) // sock为有效Socket描述符
{ 
    close(sock); // 关闭Socket，释放系统资源
} 
