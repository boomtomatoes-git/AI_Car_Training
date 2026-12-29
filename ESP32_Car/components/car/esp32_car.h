#ifndef ESP32_CAR_H
#define ESP32_CAR_H

void CarInit();
void WheelAct(int IN1, int IN2, int IN3, int IN4);
void CarMove(char cmd);

#endif // ESP32_CAR_H