import ctypes
from ctypes import wintypes

# 设置字体函数
SetConsoleFontFace = ctypes.windll.kernel32.SetConsoleFontFace
SetConsoleFontFace.argtypes = [wintypes.HANDLE, wintypes.LPCWSTR, wintypes.INT]

# 指定字体样式和大小
font_name = "Consolas"
font_size = 12

# 获取cmd窗口句柄
hConsole = ctypes.windll.kernel32.GetStdHandle(-11)

# 设置cmd窗口字体
SetConsoleFontFace(hConsole, font_name, font_size)