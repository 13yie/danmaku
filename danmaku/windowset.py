import ctypes
from ctypes import wintypes

def set_window_transparency(hwnd: int):
    # 设置WS_EX_LAYERED标志
    SetWindowLong = ctypes.windll.user32.SetWindowLongPtrW
    SetLayeredWindowAttributes = ctypes.windll.user32.SetLayeredWindowAttributes
    GWL_EXSTYLE = -20
    WS_EX_LAYERED = 0x00080000
    LWA_COLORKEY = 0x00000001
    
    # 获取窗口当前样式
    ex_style = SetWindowLong(hwnd, GWL_EXSTYLE, WS_EX_LAYERED)
    # 设置绿色(0,255,0)为透明色
    SetLayeredWindowAttributes(hwnd, 0x00FF00, 0, LWA_COLORKEY)

def set_window_topmost(hwnd: int):
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    SWP_NOSIZE = 0x0001
    HWND_TOPMOST = -1
    
    user32.SetWindowPos.argtypes = [
        wintypes.HWND,   # 窗口句柄
        wintypes.HWND,   # 插入位置
        ctypes.c_int,    # X坐标
        ctypes.c_int,    # Y坐标
        ctypes.c_int,    # 宽度
        ctypes.c_int,    # 高度
        ctypes.c_uint    # 标志
    ]
    user32.SetWindowPos.restype = wintypes.BOOL
    
    # 设置窗口置顶并移动到屏幕左上角
    user32.SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0, SWP_NOSIZE)