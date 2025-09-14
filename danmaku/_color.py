from typing import *


def hex_to_rgb(hex_color):
    try:
        hex_color = hex_color.lstrip('#')
        
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    except:
        return (0, 0, 0)

def rgb_to_hex(r, g, b):
    # 检查输入的RGB值是否在0-255范围内
    for value in (r, g, b):
        if not (0 <= value <= 255):
            raise ValueError("RGB values must be between 0 and 255.")
    
    # 将每个RGB值转换为两位十六进制字符串，并拼接在一起
    return f"#{r:02X}{g:02X}{b:02X}"

class Colorful:
    reset_txt = '\33[m'
    @staticmethod
    def change_color(fg: Tuple[int] = '', bg: Tuple[int] = '', sm: int = '', text: str = '', isprint: bool = False, reset: bool = False) -> str:

        if isinstance(fg, tuple):
            fg = "38;2;{};{};{}".format(*fg)
        if isinstance(bg, tuple):
            bg = "48;2;{};{};{}".format(*bg)
        ctl_txt = f"\33[{sm};{fg};{bg}m{text}"
        ctl_txt = ctl_txt.replace(';m', 'm').replace(';m', 'm').replace('[;', '[').replace('[;', '[')
        if reset:
            ctl_txt += '\33[m'

        if isprint:
            print(ctl_txt)
        return ctl_txt


def generate_gradient(colors, steps=100):
    """
    生成从多个RGB颜色平滑过渡的渐变列表
    
    参数:
        colors: RGB颜色元组的列表，每个元组包含3个0-255的整数
                例如: [(255, 0, 0), (0, 255, 0), (0, 0, 255)]
        steps: 渐变的总步数，默认100
        
    返回:
        包含steps个RGB元组的列表，展示从第一个颜色到最后一个颜色的平滑过渡
    """
    colors = [hex_to_rgb(color) if isinstance(color, str) else color for color in colors]


    if len(colors) < 2:
        raise ValueError("至少需要提供两个颜色")
    
    # 计算每两个相邻颜色之间需要的步数
    color_pairs = len(colors) - 1
    steps_between = steps // color_pairs
    remainder = steps % color_pairs  # 处理不能整除的情况
    
    gradient = []
    remainder_added = 0
    
    # 生成每对相邻颜色之间的过渡
    for i in range(color_pairs):
        start_r, start_g, start_b = colors[i]
        end_r, end_g, end_b = colors[i+1]
        
        # 确定当前颜色对之间的步数，分配余数
        current_steps = steps_between
        if remainder_added < remainder:
            current_steps += 1
            remainder_added += 1
        
        # 计算每个通道的步长
        r_step = (end_r - start_r) / (current_steps - 1) if current_steps > 1 else 0
        g_step = (end_g - start_g) / (current_steps - 1) if current_steps > 1 else 0
        b_step = (end_b - start_b) / (current_steps - 1) if current_steps > 1 else 0
        
        # 生成当前颜色对之间的过渡颜色
        for j in range(current_steps):
            r = int(round(start_r + r_step * j))
            g = int(round(start_g + g_step * j))
            b = int(round(start_b + b_step * j))
            
            # 确保值在0-255范围内
            r = max(0, min(255, r))
            g = max(0, min(255, g))
            b = max(0, min(255, b))
            
            gradient.append((r, g, b))
    
    return gradient



text = list("▆"*40+"welcome to danmaku"+"▆"*40)

colors = generate_gradient(["#0F0FC6", "#30A8E0", "#03FF96", "#30A8E0", "#0F0FC6"], steps=len(text))


x = 0
for s in range(len(text)-1):

    text[s] = Colorful.change_color(fg=colors[x%len(text)], text=text[s],reset=False)
    x += 1

text[-1] = Colorful.change_color(fg=colors[x%len(text)], text=text[s],reset=True)
lnk = ''.join(text)

print(lnk)

with open("welcome.txt", "w", encoding="utf-8") as f:
    f.write(lnk)