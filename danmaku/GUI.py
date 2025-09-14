import pygame
import os
import typing
from windowset import *


class style:
    main_color = (57, 197, 187)
    main_color_dark = (30, 81, 100) #"#245b6f"
    main_color_light = (83, 217, 255)#"#49cfff"
    secondary_color = (179, 0, 116)
    


    text_color = (2, 45, 97)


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


class border:
    def __init__(self, thickness=1, color=(0, 0, 0)):
        self.thickness = thickness
        self.color = color

class rectangle:
    def __init__(self, screen, width, height, x, y, background_color=None, rect_border=None, border_radius=0, fix=False,
                 click_background_color=(255, 255, 255), click_border_color=(64, 160, 255)):
        self.width = width
        self.height = height
        self.screen = screen
        self.window_width = screen.get_width()
        self.window_height = screen.get_height()
        self.x = x
        self.y = y
        self.background_color = background_color if background_color is not None else (255, 255, 255)
        self.click_background_color = click_background_color
        self.click_border_color = click_border_color
        self.background = self.background_color
        self.border = rect_border if rect_border is not None else border(1, self.background_color)
        self.border_radius = border_radius
        self.selected = False
        self.offset = (0, 0)  # 修复：初始化为元组而不是False
        self.fix = fix
 
    def draw(self):
        pygame.draw.rect(self.screen, self.border.color, (self.x, self.y, self.width, self.height), border_radius=self.border_radius)
        pygame.draw.rect(self.screen, self.background,
                         (self.x+self.border.thickness, self.y+self.border.thickness,
                          self.width-(self.border.thickness*2), self.height-(self.border.thickness*2)), border_radius=self.border_radius)
 
    def get_coordinate(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
 
    def set_coordinate(self, x, y):
        self.x = x
        self.y = y
        if x <= 0:
            self.x = 0
        if x >= self.window_width-self.width:
            self.x = self.window_width-self.width
        if y <= 0:
            self.y = 0
        if y >= self.window_height-self.height:
            self.y = self.window_height-self.height
 
    def is_clicked(self, mouse_pos):
        are = self.get_coordinate()
        if are.collidepoint(mouse_pos):
            return True
        else:
            return False
 
    def handel(self, event):  # 注意：保留原方法名以保持向后兼容
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and self.is_clicked(pygame.mouse.get_pos()):
                self.selected = True
                self.background = self.click_background_color
                self.border.color = self.click_border_color
                if self.fix:
                    point = pygame.mouse.get_pos()
                    self.offset = (point[0]-self.x, point[1]-self.y)
 
        if event.type == pygame.MOUSEMOTION:
            if self.selected and self.fix:
                point = pygame.mouse.get_pos()
                self.set_coordinate(point[0]-self.offset[0], point[1]-self.offset[1])
 
        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                self.selected = False
                self.background = self.background_color

def find_closest_number(num, lst):
    if len(lst):
        closest_num = lst[0]  # 将第一个数字设为初始的最接近数字
 
        for n in lst:
            if abs(num - n) < abs(num - closest_num):
                closest_num = n
 
        return closest_num
    return -1


class InputBox:
    """
    增强版文本输入框类，支持更多自定义选项和美化效果
    """
    os.environ["SDL_IME_SHOW_UI"] = "1"
    
    def __init__(self, screen, x, y, width, height,
                 font=None,
                 text_color=(0, 0, 0),
                 background_color=(255, 255, 255),
                 border_color=(0, 0, 0),
                 border_thickness=1,
                 active_border_color=(64, 160, 255),
                 active_background_color=None,
                 cursor_color=(0, 0, 0),
                 placeholder_text="",
                 placeholder_color=(150, 150, 150),
                 border_radius=-1,
                 borders_radius=(-1, -1, -1, -1),):
        """
        初始化增强版文本输入框
        
        参数:
        - screen: pygame显示屏幕
        - width, height: 输入框尺寸
        - x, y: 输入框位置
        - font: 字体，默认为系统字体20号
        - text_color: 文字颜色
        - background_color: 背景颜色
        - border_color: 边框颜色
        - border_thickness: 边框粗细
        - active_border_color: 激活时边框颜色
        - active_background_color: 激活时背景颜色
        - cursor_color: 光标颜色
        - placeholder_text: 占位符文本
        - placeholder_color: 占位符文本颜色
        - border_radius: 边框圆角半径
        - padding: 文本内边距 (水平, 垂直)
        - borders_radius: (左上, 右上, 右下, 左下)边框圆角半径
        """
        self.screen = screen
        self.text = ""
        self.buf_text = ""
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.text_color = text_color
        self.background_color = background_color
        self.border_color = border_color
        self.border_thickness = border_thickness
        self.active_border_color = active_border_color
        self.active_background_color = active_background_color if active_background_color else background_color
        self.cursor_color = cursor_color
        self.placeholder_text = placeholder_text
        self.placeholder_color = placeholder_color
        self.border_radius = border_radius
        self.borders_radius = borders_radius
        self.padding_x, self.padding_y = (5, 5)
        
        self.visible = True
        # 创建矩形对象
        self.rect = rectangle(screen, width, height, x, y, 
                              background_color=background_color,
                              rect_border=border(border_thickness, border_color),
                              click_background_color=active_background_color if active_background_color else background_color,
                              click_border_color=active_border_color)
        
        # 字体设置
        self.font = font if font is not None else pygame.font.SysFont("simhei", 20)
        self.active = False
        point = self.rect.get_coordinate()
        pygame.key.set_text_input_rect((point.left, point.top + 10, point.width, point.height))
        pygame.key.stop_text_input()
        self.cursor = -1
        self.cursor_visible = True
        self.cursor_blink_time = 0
        self.cursor_blink_interval = 500  # 毫秒
        
        # 父容器支持
        self.parent = None
        
    def set_parent(self, parent):
        """设置父容器"""
        self.parent = parent
        
    def get_absolute_position(self):
        """获取绝对位置"""
        if self.parent:
            return (self.parent.rect.x + self.x, self.parent.rect.y + self.y)
        return (self.x, self.y)
        
    def draw(self):
        if not self.visible:
            return
            
        # 更新矩形位置为绝对位置
        abs_x, abs_y = self.get_absolute_position()
        self.rect.x = abs_x
        self.rect.y = abs_y
        
        # 绘制带圆角的背景
        if self.border_radius > 0 or self.borders_radius != (-1, -1 -1, -1):
            self._draw_rounded_rect()
        else:
            self.rect.draw()
            
        # 绘制文本
        display_text = self.text if self.text else self.placeholder_text
        text_color = self.text_color if self.text else self.placeholder_color
        
        font_range = self.font.size(display_text)
        if font_range[0] <= self.width - 2*self.padding_x:
            self.buf_text = display_text
            text_surface = self.font.render(display_text, True, text_color)
            text_x = abs_x + self.padding_x
            text_y = abs_y + (self.height / 2 - self.font.get_height() / 2)
            self.screen.blit(text_surface, (text_x, text_y))
        else:
            # 文本过长时的处理
            res = 0
            while True:
                if self.font.size(display_text[res::])[0] <= self.width - 2*self.padding_x:
                    self.buf_text = display_text[res::]
                    text_surface = self.font.render(display_text[res::], True, text_color)
                    text_x = abs_x + self.padding_x
                    text_y = abs_y + (self.height / 2 - self.font.get_height() / 2)
                    self.screen.blit(text_surface, (text_x, text_y))
                    break
                res += 1
                
        # 绘制光标
        if self.active:
            current_time = pygame.time.get_ticks()
            if current_time - self.cursor_blink_time > self.cursor_blink_interval:
                self.cursor_visible = not self.cursor_visible
                self.cursor_blink_time = current_time
                
            if self.cursor_visible:
                if self.cursor == -1:
                    font_size = self.font.size(display_text)
                    y_start = abs_y + self.padding_y
                    y_end = abs_y + self.height - self.padding_y
                    if font_size[0] <= self.width - 2*self.padding_x:
                        x = abs_x + self.padding_x + font_size[0]
                    else:
                        x = abs_x + self.width - self.padding_x
                    pygame.draw.line(self.screen, self.cursor_color, (x, y_start), (x, y_end), 2)
                else:
                    y_start = abs_y + self.padding_y
                    y_end = abs_y + self.height - self.padding_y
                    x = abs_x + self.padding_x + self.font.size(self.buf_text[0:self.cursor])[0]
                    pygame.draw.line(self.screen, self.cursor_color, (x, y_start), (x, y_end), 2)
 
    def _draw_rounded_rect(self):
        """
        绘制圆角矩形
        """
        abs_x, abs_y = self.get_absolute_position()
        # 绘制边框
        outer_rect = pygame.Rect(abs_x, abs_y, self.width, self.height)
        pygame.draw.rect(self.screen, self.rect.border.color, outer_rect, border_radius=self.border_radius, 
                         border_bottom_left_radius=self.borders_radius[0], border_bottom_right_radius=self.borders_radius[1], 
                         border_top_left_radius=self.borders_radius[2], border_top_right_radius=self.borders_radius[3])
        
        # 绘制背景
        inner_rect = pygame.Rect(
            abs_x + self.rect.border.thickness,
            abs_y + self.rect.border.thickness,
            self.width - 2 * self.rect.border.thickness,
            self.height - 2 * self.rect.border.thickness
        )
        inner_radius = max(0, self.border_radius - self.rect.border.thickness)
        pygame.draw.rect(self.screen, self.rect.background, inner_rect, border_radius=inner_radius, 
                         border_bottom_left_radius=self.borders_radius[0], border_bottom_right_radius=self.borders_radius[1], 
                         border_top_left_radius=self.borders_radius[2], border_top_right_radius=self.borders_radius[3])
 
    def handle(self, event):
        """
        处理事件
        """
        # 更新矩形位置为绝对位置以进行点击检测
        abs_x, abs_y = self.get_absolute_position()
        original_x, original_y = self.rect.x, self.rect.y
        self.rect.x, self.rect.y = abs_x, abs_y
        self.rect.handel(event)
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if self.rect.is_clicked(pygame.mouse.get_pos()):
                    self.active = True
                    pygame.key.start_text_input()
                    self.rect.border.color = self.rect.click_border_color
                    self.rect.background = self.rect.click_background_color
                    # 计算光标位置
                    point = pygame.mouse.get_pos()
                    x_point = point[0] - abs_x
                    if self.buf_text:  # 只有在有文本时才计算光标位置
                        x = [self.font.size(self.buf_text[:i])[0] for i in range(len(self.buf_text) + 1)]
                        n = find_closest_number(x_point - self.padding_x, x)
                        try:
                            if x_point - self.padding_x > max(x):
                                self.cursor = -1
                            else:
                                self.cursor = x.index(n)
                        except ValueError:
                            self.cursor = -1
                    else:
                        self.cursor = -1
                else:
                    self.active = False
                    self.rect.border.color = self.border_color
                    self.rect.background = self.background_color
        if self.active:
            if event.type == pygame.TEXTINPUT:
                if self.cursor == -1:
                    self.text += event.text
                    point = self.rect.get_coordinate()
                    pygame.key.set_text_input_rect((point.left, point.top + 10, point.width, point.height))
                else:
                    self.text = self.text[0:self.cursor] + event.text + self.text[self.cursor:]
                    self.cursor += 1
                # 重置光标闪烁
                self.cursor_visible = True
                self.cursor_blink_time = pygame.time.get_ticks()
                
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN or event.key == pygame.K_KP_ENTER:  # 回车键
                    # 返回输入框的文本
                    return self.text
                    
                elif event.key == pygame.K_BACKSPACE:  # 退格键
                    if self.cursor == -1:
                        self.text = self.text[:-1]
                    elif self.cursor == 0:
                        pass
                    else:
                        self.text = self.text[:self.cursor-1] + self.text[self.cursor:]
                        self.cursor -= 1
                    # 重置光标闪烁
                    self.cursor_visible = True
                    self.cursor_blink_time = pygame.time.get_ticks()
                    
                elif event.key == pygame.K_DELETE:  # 删除键
                    if self.cursor == -1:
                        pass
                    elif self.cursor >= len(self.text):
                        pass
                    else:
                        self.text = self.text[:self.cursor] + self.text[self.cursor+1:]
                    # 重置光标闪烁
                    self.cursor_visible = True
                    self.cursor_blink_time = pygame.time.get_ticks()
                    
                elif event.key == pygame.K_LEFT:  # 左箭头键
                    if self.cursor == -1:
                        self.cursor = len(self.text) - 1
                    elif self.cursor > 0:
                        self.cursor -= 1
                    # 重置光标闪烁
                    self.cursor_visible = True
                    self.cursor_blink_time = pygame.time.get_ticks()
                    
                elif event.key == pygame.K_RIGHT:  # 右箭头键
                    if self.cursor < len(self.text) - 1:
                        self.cursor += 1
                    elif self.cursor >= len(self.text) - 1:
                        self.cursor = -1
                    # 重置光标闪烁
                    self.cursor_visible = True
                    self.cursor_blink_time = pygame.time.get_ticks()
                    
                elif event.key == pygame.K_HOME:  # Home键
                    self.cursor = 0
                    # 重置光标闪烁
                    self.cursor_visible = True
                    self.cursor_blink_time = pygame.time.get_ticks()
                    
                elif event.key == pygame.K_END:  # End键
                    self.cursor = -1
                    # 重置光标闪烁
                    self.cursor_visible = True
                    self.cursor_blink_time = pygame.time.get_ticks()
        
        # 恢复矩形的相对位置
        self.rect.x, self.rect.y = original_x, original_y
        # 如果没有特殊事件需要返回，则返回None
        return None

    def hide(self):
        self.visible = False
    def show(self):
        self.visible = True

    def get_text(self):
        """
        获取输入框文本
        """
        return self.text
        
    def set_text(self, text):
        """
        设置输入框文本
        """
        self.text = text
        
    def clear_text(self):
        """
        清空输入框文本
        """
        self.text = ""
        self.cursor = -1


class Button:
    """按钮组件类"""
    def __init__(self, screen, x, y, width, height, text, font,
                 bg_color=(200, 200, 200),
                 text_color=(0, 0, 0),
                 border_color=(0, 0, 0),
                 border_width=2,
                 border_radius=-1,
                 borders_radius=(-1, -1, -1, -1),
                 hover_bg_color=None,
                 hover_text_color=None,
                 click_event: typing.Callable|None=None,
                 hover_event: typing.Callable|None=None):
        self.screen = screen
        self.x = x  # 相对x坐标
        self.y = y  # 相对y坐标
        self.width = width
        self.height = height
        self.rect = pygame.Rect(x, y, width, height)  # 这将是相对坐标矩形
        self.text = text
        self.font = font
        self.bg_color = bg_color
        self.text_color = text_color
        self.border_color = border_color
        self.border_width = border_width
        self.border_radius = border_radius
        self.borders_radius = borders_radius
        self.hover_bg_color = hover_bg_color if hover_bg_color is not None else bg_color
        self.hover_text_color = hover_text_color if hover_text_color is not None else text_color
        self.click_event = click_event
        self.hover_event = hover_event
        self.text_surface = self.font.render(text, True, text_color)
        self.visible = True
        self.parent = None  # 父容器
        self.is_clicked = False
        self.is_hovered = False  # 鼠标悬停状态
        
    def set_parent(self, parent):
        """设置父容器"""
        self.parent = parent
        
    def get_absolute_rect(self):
        """获取绝对位置的矩形"""
        if self.parent: 
            return pygame.Rect(
                self.parent.rect.x + self.x,
                self.parent.rect.y + self.y,
                self.width,
                self.height
            )
        return pygame.Rect(self.x, self.y, self.width, self.height)
        
    def handle(self, event):
        """处理按钮事件"""
        abs_rect = self.get_absolute_rect()
        
        # 更新上一次的悬停状态


        # 处理鼠标移动事件，检测悬停状态
        if event.type == pygame.MOUSEMOTION:
            if abs_rect.collidepoint(event.pos):
                self.is_hovered = True
                if self.hover_event is not None:
                    self.hover_event(self, event)
            else:
                self.is_hovered = False
        
        # 处理鼠标点击事件
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # 左键点击
                abs_rect = self.get_absolute_rect()
                if abs_rect.collidepoint(event.pos):
                    self.is_clicked = True
                    if self.click_event is not None:
                        self.click_event(self, event)
                else:
                    self.is_clicked = False
        return False

    def hide(self):
        self.visible = False
        self.is_hovered = False  # 隐藏时重置悬停状态
    def show(self):
        self.visible = True

    def draw(self):
        if not self.visible:
            return
        """绘制按钮"""
        abs_rect = self.get_absolute_rect()
        
        # 根据悬停状态选择颜色
        current_bg_color = self.hover_bg_color if self.is_hovered else self.bg_color
        current_text_color = self.hover_text_color if self.is_hovered else self.text_color
        
        # 重新渲染文本表面（如果颜色发生变化）
        if current_text_color != self.text_color or self.is_hovered != hasattr(self, '_last_hover_state'):
            self.text_surface = self.font.render(self.text, True, current_text_color)
            self._last_hover_state = self.is_hovered
        
        # 绘制背景和边框
        if current_bg_color is not None:
            pygame.draw.rect(self.screen, current_bg_color, abs_rect, border_radius=self.border_radius, 
                         border_bottom_left_radius=self.borders_radius[0], border_bottom_right_radius=self.borders_radius[1], 
                         border_top_left_radius=self.borders_radius[2], border_top_right_radius=self.borders_radius[3])
        if self.border_width > 0:
            pygame.draw.rect(self.screen, self.border_color, abs_rect, self.border_width, border_radius=self.border_radius,
                         border_bottom_left_radius=self.borders_radius[0], border_bottom_right_radius=self.borders_radius[1], 
                         border_top_left_radius=self.borders_radius[2], border_top_right_radius=self.borders_radius[3])
        
        # 绘制文本（居中）
        text_x = abs_rect.x + (abs_rect.width - self.text_surface.get_width()) // 2
        text_y = abs_rect.y + (abs_rect.height - self.text_surface.get_height()) // 2
        self.screen.blit(self.text_surface, (text_x, text_y))




class Label:
    """标签组件类，用于显示文本信息"""
    def __init__(self, screen, x, y, text, font, 
                 height=None,
                 text_color=(0, 0, 0), 
                 bg_color=None,
                 border_radius=-1):
        self.screen = screen
        self.x = x
        self.y = y
        self.height = height
        self.text = text
        self.font = font
        self.text_color = text_color
        self.background_color = bg_color
        self.visible = True
        self.parent = None  # 父容器
        self.text_surface = self.font.render(self.text, True, self.text_color)
        self.border_radius = border_radius
        
    def set_parent(self, parent):
        """设置父容器"""
        self.parent = parent
        
    def get_absolute_position(self):
        """获取绝对位置"""
        if self.parent:
            return (self.parent.rect.x + self.x, self.parent.rect.y + self.y)
        return (self.x, self.y)
        
    def draw(self):
        if not self.visible:
            return
            
        """绘制标签"""
        abs_x, abs_y = self.get_absolute_position()
        
        # 绘制背景（如果指定）
        if self.background_color is not None:
            text_rect = self.text_surface.get_rect()
            if self.height is not None:
                text_rect.height = self.height
            text_rect.x = abs_x
            text_rect.y = abs_y
            pygame.draw.rect(self.screen, self.background_color, text_rect, border_radius=self.border_radius)
            
        # 绘制文本
        self.screen.blit(self.text_surface, (abs_x, abs_y))
    
    def handle(self, event):
        """处理标签事件"""
        pass

    def set_text(self, text):
        """设置标签文本"""
        self.text = text
        self.text_surface = self.font.render(self.text, True, self.text_color)
        
    def get_text(self):
        """获取标签文本"""
        return self.text
        
    def hide(self):
        self.visible = False
        
    def show(self):
        self.visible = True


class Container:
    """
    表单类，作为screen的子表面(subsurface)，可以拖拽
    """
    def __init__(self, screen, x, y, width, height, 
                 bg_color=None, border_color=None, border_radius=-1):
        """
        初始化表单
        
        参数:
        - screen: pygame显示屏幕
        - x, y: 表单位置
        - width, height: 表单尺寸
        - bg_color: 背景颜色
        """
        self.screen = screen
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.bg_color = bg_color
        self.bor_color = border_color
        self.border_radius = border_radius
        self.rect = pygame.Rect(x, y, width, height)
        
        # 拖拽相关属性
        self.dragging = False
        self.offset_x = 0
        self.offset_y = 0
        
        # 子组件列表
        self.components = []
        
    def add_component(self, component):
        """添加子组件"""
        component.set_parent(self)
        self.components.append(component)
        
    def handle(self, event):
        """
        处理表单事件
        """
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # 左键点击
                # 检查鼠标是否点击在表单上
                if self.rect.collidepoint(event.pos):
                    self.dragging = True
                    # 计算鼠标相对于表单的偏移量
                    self.offset_x = self.rect.x - event.pos[0]
                    self.offset_y = self.rect.y - event.pos[1]
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:  # 左键释放
                self.dragging = False
        elif event.type == pygame.MOUSEMOTION:
            # 如果正在拖拽，则更新表单位置
            if self.dragging:
                self.rect.x = event.pos[0] + self.offset_x
                self.rect.y = event.pos[1] + self.offset_y
                # 确保表单不会移出屏幕
                self.rect.x = max(0, min(self.rect.x, self.screen.get_width() - self.rect.width))
                self.rect.y = max(0, min(self.rect.y, self.screen.get_height() - self.rect.height))
                
        # 处理子组件事件
        for component in self.components:
            component.handle(event)
                
    def draw(self):
        """
        绘制表单
        """
        # 绘制表单背景
        if self.bg_color is not None:
            pygame.draw.rect(self.screen, self.bg_color, self.rect, border_radius=self.border_radius)
        # 绘制表单边框
        if self.bor_color is not None:
            pygame.draw.rect(self.screen, (0, 0, 0), self.rect, 2, self.border_radius)
        
        # 绘制子组件
        for component in self.components:
            component.draw()
        
    def get_subsurface(self):
        """
        获取表单区域的子表面，用于在其上绘制其他组件
        注意：由于pygame subsurface的限制，当表单移动时需要重新获取
        """
        # 确保rect在屏幕范围内
        clamped_rect = self.rect.clamp(self.screen.get_rect())
        try:
            return self.screen.subsurface(clamped_rect)
        except pygame.error:
            # 如果无法创建subsurface，则返回主屏幕
            return self.screen

class Optionbar:
    """选项栏控件集"""

    def __init__(self, screen):
        self.screen = screen
        self.visible = False
        self.hover_time = 0
        self.HOVER_DELAY = 500  # 500ms延迟隐藏

        # 定义位置和尺寸
        x, y = 50, 50
        width, height = 400, 300

        text_font = pygame.font.SysFont("SIMHEI", 18)
        title_font = pygame.font.SysFont("SIMHEI", 20)

        
        # 颜色定义
        BLACK = (10, 10, 10)
        WHITE = (255, 255, 255)
        GREEN = (0, 200, 0)
        GRAY = (150, 150, 150)
        RED = (255, 0, 0)
        BLUE = (0, 0, 255)
        YELLOW = (255, 255, 0)
        PURPLE = (255, 0, 255)
        PINK = (255, 192, 203)
        CYAN = (0, 255, 255)
        ORANGE = (255, 165, 0)
        DARK_GRAY = (50, 50, 50)  # 黑灰色

        # 可用颜色选项
        COLOR_OPTIONS = [
            {"name": "白色", "value": WHITE},
            {"name": "红色", "value": RED},
            {"name": "绿色", "value": GREEN},
            {"name": "蓝色", "value": BLUE},
            {"name": "黄色", "value": YELLOW},
            {"name": "紫色", "value": PURPLE},
            {"name": "青色", "value": CYAN},
            {"name": "橙色", "value": ORANGE},
            {"name": "粉色", "value": PINK},
            {"name": "灰色", "value": GRAY},
            {"name": "黑色", "value": BLACK}
        ]

        # 可用大小选项
        SIZE_OPTIONS = [
            {"name": "中", "value": 20},
            {"name": "大", "value": 30},
            {"name": "超大", "value": 40},
            {"name": "贼大", "value": 80}
        ]

        # 可用速度选项
        SPEED_OPTIONS = [
            {"name": "慢速", "value": 1.5},
            {"name": "中速", "value": 3.0},
            {"name": "快速", "value": 5.0},
            {"name": "极快", "value": 7.0}
        ]

        # 创建容器，使用黑灰色背景
        self.container = Container(screen, x, y, width, height, bg_color=DARK_GRAY, border_radius=20)
        
        # 颜色选择部分
        color_label_y = 10
        color_label = Label(screen, 10, color_label_y, text="颜色:", font=title_font, text_color=WHITE, border_radius=5)
        self.container.add_component(color_label)

        # 颜色输入框(在"颜色选择"文本的下方)
        self.color_input = InputBox(screen, 10, color_label_y + 30, 150, 30, 
                                   font=text_font,
                                   text_color=WHITE,
                                   background_color=(80, 80, 80),
                                   border_color=(100, 100, 100),
                                   border_thickness=1,
                                   border_radius=5,
                                   placeholder_text="#000000")
        
        self.container.add_component(self.color_input)

        # 显示输入颜色的label(在颜色输入框的右边)
        self.color_display = Label(screen, 170, color_label_y + 30, height=30, text="     ", font=text_font, border_radius=5, 
                  bg_color=(0, 0, 0))  # 默认黑色
        self.container.add_component(self.color_display)
        
        # 颜色选择按钮
        color_btn_start_x = 10
        color_btn_start_y = color_label_y + 70
        color_btn_width = 25
        color_btn_height = 25
        color_btn_margin = 5
        
        for i, c in enumerate(COLOR_OPTIONS):
            row = i // 6
            col = i % 6
            btn_x = color_btn_start_x + col * (color_btn_width + color_btn_margin)
            btn_y = color_btn_start_y + row * (color_btn_height + color_btn_margin)
            
            # 为每个颜色按钮创建点击事件处理函数
            def make_color_handler(color_value, hex_color):
                def handler(button, event):
                    self.color_input.set_text(hex_color)
                    self.color_display.background_color = color_value
                return handler
            
            hex_color = rgb_to_hex(c["value"][0], c["value"][1], c["value"][2])
            # 创建颜色按钮
            color_button = Button(screen, btn_x, btn_y, color_btn_width, color_btn_height, text="", font=text_font,
                                bg_color=c["value"],
                                border_color=(50, 50, 50),
                                border_width=1,
                                click_event=make_color_handler(c["value"], hex_color),
                                border_radius=3)
            self.container.add_component(color_button)
            
        # 字体大小选择部分
        size_label_y = color_btn_start_y + 2 * (color_btn_height + color_btn_margin) + 10
        size_label = Label(screen, 10, size_label_y, text="大小:", font=title_font, text_color=WHITE, border_radius=5)
        self.container.add_component(size_label)
        
        # 大小选择按钮
        size_btn_start_x = 10
        size_btn_start_y = size_label_y + 30
        size_btn_width = 60
        size_btn_height = 25
        size_btn_margin = 5
        
        self.size_buttons = []
        self.size_values = []  # 存储每个按钮对应的大小值
        for i, s in enumerate(SIZE_OPTIONS):
            btn_x = size_btn_start_x + i * (size_btn_width + size_btn_margin)
            # 为每个大小按钮创建点击事件处理函数
            def make_size_handler(size_value, button_index):
                def handler(button, event):
                    # 更新按钮状态
                    for btn in self.size_buttons:
                        btn.border_width = 0
                    button.border_width = 3
                    # 保存选中的大小值
                    self.selected_size = size_value
                    # 更新当前选中的按钮索引

                    self.selected_size_index = button_index
                return handler
            
            # 解决闭包问题
            click_handler = make_size_handler(s["value"], i)
            # 创建按钮
            size_button = Button(screen, btn_x, size_btn_start_y, size_btn_width, size_btn_height, 
                               text=s["name"], font=text_font,
                               bg_color=style.main_color,
                               text_color=(0, 0, 0),
                               border_color= style.secondary_color,
                               border_width=1,
                               hover_text_color=style.main_color_light,
                               hover_bg_color=style.main_color_dark,
                               border_radius=3,
                               click_event=click_handler)
            self.size_buttons.append(size_button)
            self.size_values.append(s["value"])
            self.container.add_component(size_button)
            
        # 速度选择部分
        speed_label_y = size_btn_start_y + size_btn_height + 20
        speed_label = Label(screen, 10, speed_label_y, text="速度:", font=title_font, text_color=WHITE, border_radius=5)
        self.container.add_component(speed_label)
        
        # 速度选择按钮
        speed_btn_start_x = 10
        speed_btn_start_y = speed_label_y + 30
        speed_btn_width = 60
        speed_btn_height = 25
        speed_btn_margin = 5
        
        self.speed_buttons = []
        self.speed_values = []  # 存储每个按钮对应的速度值
        for i, s in enumerate(SPEED_OPTIONS):
            btn_x = speed_btn_start_x + i * (speed_btn_width + speed_btn_margin)
            # 为每个速度按钮创建点击事件处理函数
            def make_speed_handler(speed_value, button_index):
                def handler(button, event):
                    # 更新按钮状态
                    for btn in self.speed_buttons:
                        btn.border_width = 0
                    button.border_width = 3
                    # 保存选中的速度值
                    self.selected_speed = speed_value
                    # 更新当前选中的按钮索引
                    self.selected_speed_index = button_index
                return handler
            
            # 解决闭包问题
            click_handler = make_speed_handler(s["value"], i)
            speed_button = Button(screen, btn_x, speed_btn_start_y, speed_btn_width, speed_btn_height, 
                                text=s["name"], font=text_font,
                                bg_color=style.main_color,
                               text_color=(0, 0, 0),
                               border_color= style.secondary_color,
                               border_width=1,
                               hover_text_color=style.main_color_light,
                               hover_bg_color=style.main_color_dark,
                               border_radius=3,
                               click_event=click_handler)
            self.speed_buttons.append(speed_button)
            self.speed_values.append(s["value"])
            self.container.add_component(speed_button)
        
        # 默认选中第一个大小和速度按钮
        if self.size_buttons:
            self.size_buttons[0].border_width = 3
            self.selected_size = SIZE_OPTIONS[0]["value"]
            self.selected_size_index = 0
        if self.speed_buttons:
            self.speed_buttons[0].border_width = 3
            self.selected_speed = SPEED_OPTIONS[0]["value"]
            self.selected_speed_index = 0
            
        # 监听颜色输入框的变化
        self.last_color_text = ""
        
        # 用于跟踪Inputbar的位置
        self.inputbar_container = None
        self.initial_offset_x = 0
        self.initial_offset_y = 0

    def set_inputbar_container(self, inputbar_container):
        """设置要跟踪的Inputbar容器"""
        self.inputbar_container = inputbar_container
        # 计算初始偏移量
        if self.inputbar_container:
            self.initial_offset_x = self.container.rect.x - self.inputbar_container.rect.x
            self.initial_offset_y = self.container.rect.y - self.inputbar_container.rect.y

    def update_position(self):
        """更新Optionbar的位置以跟随Inputbar"""
        if self.inputbar_container:
            new_x = self.inputbar_container.rect.x + self.initial_offset_x
            new_y = self.inputbar_container.rect.y + self.initial_offset_y
            
            # 确保Optionbar不会移出屏幕
            new_x = max(0, min(new_x, self.screen.get_width() - self.container.rect.width))
            new_y = max(0, min(new_y, self.screen.get_height() - self.container.rect.height))
            
            self.container.rect.x = new_x
            self.container.rect.y = new_y

    def draw(self):
        if not self.visible:
            return
        self.container.draw()
        
    def handle(self, event):
        if not self.visible:
            return
            
        # 处理子组件事件，但不处理容器的拖拽事件
        for component in self.container.components:
            component.handle(event)
        
        # 检查鼠标是否在Optionbar上
        if event.type == pygame.MOUSEMOTION:
            abs_rect = pygame.Rect(self.container.rect.x, self.container.rect.y, 
                                  self.container.rect.width, self.container.rect.height)
            if abs_rect.collidepoint(event.pos):
                self.hover_time = pygame.time.get_ticks()
                
        # 处理颜色输入框文本变化
        current_color_text = self.color_input.get_text()
        if current_color_text != self.last_color_text:
            self.last_color_text = current_color_text
            # 尝试将输入文本解析为颜色
            try:
                color = hex_to_rgb(current_color_text)
                self.color_display.background_color = color
            except:
                # 如果不是有效的十六进制颜色，保持当前颜色
                pass

    def show(self):
        self.visible = True
        self.hover_time = pygame.time.get_ticks()
        
    def hide(self):
        """延迟隐藏Optionbar，只有在鼠标离开一段时间后才隐藏"""
        current_time = pygame.time.get_ticks()
        if current_time - self.hover_time > self.HOVER_DELAY:
            self.visible = False

    def hide_immediately(self):
        """立即隐藏Optionbar"""
        self.visible = False

    def is_hovered(self, pos):
        """检查指定位置是否在Optionbar区域内"""
        if not self.visible:
            return False
        abs_rect = pygame.Rect(self.container.rect.x, self.container.rect.y, 
                              self.container.rect.width, self.container.rect.height)
        return abs_rect.collidepoint(pos)
        
    def get_danmaku_params(self):
        """获取弹幕参数"""
        params = {
            'color': (255, 255, 255),  # 默认白色
            'size': self.selected_size if hasattr(self, 'selected_size') else 24,
            'speed': self.selected_speed if hasattr(self, 'selected_speed') else 3.0
        }
        
        # 尝试从颜色输入框获取颜色
        color_text = self.color_input.get_text()
        if color_text:
            try:
                color = hex_to_rgb(color_text)
                params['color'] = color
            except:
                # 如果解析失败，使用颜色显示框的颜色
                if hasattr(self.color_display, 'background_color') and self.color_display.background_color:
                    params['color'] = self.color_display.background_color
        
        return params


class Inputbar:
    """输入控件集"""
    def __init__(self, screen):
        

        bgcolor = (200, 200, 255)

        contpos = (screen.get_width() // 2, screen.get_height()-100)
        contsize = (350, 50)

        self.container = Container(screen, contpos[0], contpos[1], contsize[0], contsize[1])
        
        setbtnpos = (3, 3)
        setbtnsize = (contsize[0]*0.1-3, contsize[1]-3)

        inputpos = (setbtnpos[0]+setbtnsize[0], setbtnpos[1])
        inputsize = (contsize[0]*0.7-3, contsize[1]-3)

        sbtnpos = (inputpos[0]+inputsize[0]-1, inputpos[1])
        sbtnsize = (contsize[0]*0.2, contsize[1]-3)

        # 设置Optionbar的位置在输入框上方
        optionbar_x = screen.get_width() // 2 - 200  # Optionbar宽度为400，所以从中间减去200
        optionbar_y = screen.get_height() - 400  # 在屏幕底部上方留出空间
        self.optionbar = Optionbar(screen)
        self.optionbar.container.rect.x = optionbar_x
        self.optionbar.container.rect.y = optionbar_y
        
        # 设置Optionbar跟踪Inputbar
        self.optionbar.set_inputbar_container(self.container)
        
        self.option_button = Button(screen, setbtnpos[0], setbtnpos[1], setbtnsize[0], setbtnsize[1],
                                  text=" A", 
                                  font=pygame.font.SysFont("SIMHEI", 17, False),
                                  bg_color=bgcolor,
                                  hover_bg_color=(180, 180, 255),  # 悬停时的颜色
                                  border_width=0,
                                  borders_radius=(20, 0, 20, 0),
                                  hover_event=lambda button, event: self.optionbar.show(),  # 鼠标悬停时显示
                                  click_event=lambda button, event: self.optionbar.hide_immediately() if self.optionbar.visible else self.optionbar.show())  # 点击切换显示/隐藏
        # 初始化时隐藏Optionbar
        self.optionbar.hide()

        self.input_box = InputBox(screen, inputpos[0], inputpos[1], inputsize[0], inputsize[1],
                                   font=pygame.font.SysFont("SIMHEI", 15), 
                                   placeholder_text="想要写弹幕吗", 
                                   background_color=bgcolor,
                                   text_color=(63, 63, 63),
                                   cursor_color=style.main_color,
                                   border_thickness=0,
                                   active_border_color=(250, 0, 217)
                                   )
        
        self.send_button = Button(screen, sbtnpos[0], sbtnpos[1], sbtnsize[0], sbtnsize[1], text="发送", 
                                  font=pygame.font.SysFont("SIMHEI", 15),
                                  bg_color=style.main_color,
                                  hover_bg_color=(120, 200, 150),  # 悬停时的颜色
                                  border_width=0,
                                  borders_radius=(0, 20, 0, 20)
                                  )


        self.container.add_component(self.option_button)
        self.container.add_component(self.input_box)
        self.container.add_component(self.send_button)
        
        # 添加一个时钟用于跟踪Optionbar的显示时间
        self.optionbar_hover_time = 0
        self.OPTIONBAR_DELAY = 500  # 500ms延迟隐藏

    def draw(self):
        self.container.draw()
        if self.optionbar.visible:
            self.optionbar.draw()
    
    def handle(self, event):
        # 先处理容器事件（包括拖拽）
        self.container.handle(event)
        
        # 更新Optionbar位置以跟随Inputbar
        self.optionbar.update_position()
        
        # 处理Optionbar的显示/隐藏逻辑
        if event.type == pygame.MOUSEMOTION:
            # 检查鼠标是否悬停在option_button上
            if self.option_button.is_hovered:
                self.optionbar.show()
                self.optionbar_hover_time = pygame.time.get_ticks()
            else:
                # 检查鼠标是否在Optionbar上
                if self.optionbar.is_hovered(event.pos):
                    self.optionbar.show()
                    self.optionbar_hover_time = pygame.time.get_ticks()
                else:
                    # 延迟隐藏Optionbar
                    current_time = pygame.time.get_ticks()
                    if current_time - self.optionbar_hover_time > self.OPTIONBAR_DELAY:
                        self.optionbar.hide()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # 点击其他地方时隐藏Optionbar
            if not self.option_button.is_hovered and not self.optionbar.is_hovered(event.pos):
                self.optionbar.hide()
                        
        self.optionbar.handle(event)

if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    font = pygame.font.SysFont("SIMHEI", 36)
    
    inputbar = Inputbar(screen)



    clock = pygame.time.Clock()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # 左键点击
                    if inputbar.send_button.handle(event):  # 注意：这里需要特殊处理，因为btn已经在form.components中
                        print("Button clicked!")
                        print("Input text:", inputbar.input_box.get_text())
        
            # 只需要处理form的事件，因为它会传递给子组件
            inputbar.handle(event)

        screen.fill((255, 255, 255))
        inputbar.draw()
        
        pygame.display.update()
        clock.tick(60)