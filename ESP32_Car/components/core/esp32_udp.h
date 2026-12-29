#ifndef ESP32_UDP_H
#define ESP32_UDP_H

#include <stdint.h>

int esp32_udp_init(int port);
void esp32_udp_send(int sock, const char * ip, int port, const uint8_t * data, int len);
int esp32_udp_recv(int sock, char *data, int len);
void esp32_udp_close(int sock);

#endif // ESP32_UDP_H
