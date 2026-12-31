# -*- coding: utf-8 -*-
"""Day09 练习：用对象组合把 CarCmd 和 CarImg 封装为 CarControl 的骨架。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cartask import CarCmd, CarImg


class CarControlDemo:
    def __init__(self):
        self.cmd = CarCmd()
        self.img = CarImg()

    def show_members(self):
        print("CarControlDemo 组合了:", type(self.cmd).__name__, "+", type(self.img).__name__)


if __name__ == "__main__":
    demo = CarControlDemo()
    demo.show_members()
