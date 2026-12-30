# -*- coding: utf-8 -*-
"""Day06 课堂练习：跨文件调用 encode_cmd，验证异常处理"""
from utils import encode_cmd

for cmd in ["F", "X", "S"]:  # 依次测试三个指令
    try:
        data = encode_cmd(cmd)
        print(data)
    except ValueError as err:
        print("处理失败 :", err)
