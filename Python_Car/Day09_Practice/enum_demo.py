# -*- coding: utf-8 -*-
"""Day09 枚举练习：定义并使用 MoveType。"""
from enum import Enum


class MoveType(Enum):
    Forward = 0
    Backward = 1
    TurnLeft = 2
    TurnRight = 3
    Stop = 4
    NoneType = 5


if __name__ == "__main__":
    for name, member in MoveType.__members__.items():
        print(name, "=", member.value)
    print("Forward is MoveType.Forward:", MoveType.Forward is MoveType.Forward)
    print("Stop name/value:", MoveType.Stop.name, MoveType.Stop.value)
