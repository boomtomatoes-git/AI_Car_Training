# -*- coding: utf-8 -*-
"""Day06 课堂练习：指令编码工具函数（依据课堂笔记整理）"""


def encode_cmd(cmd):  # 接收字符串指令，返回字节数据
    if cmd not in ("F", "B", "L", "R", "S"):  # 校验指令
        raise ValueError("无效指令")  # 主动报告参数错误
    return cmd.encode("utf-8")  # 返回编码结果
