import pygame
import socket
import threading
import json
import random
import time
from pygame.locals import *
from GUI import *
from windowset import *
from art import good_show


class DanmakuClient:
    def __init__(self, host='localhost', port=12345):
        # 初始化Pygame
        pygame.init()
        pygame.font.init()
        
        # 屏幕设置
        self.width, self.height = pygame.display.Info().current_w, pygame.display.Info().current_h
        self.screen = pygame.display.set_mode((self.width, self.height), pygame.NOFRAME)
        


        os.environ['SDL_VIDEO_WINDOW_POS'] = "{},{}".format(0, 0)

        self.transparent_color = (0, 255, 0)
        self.screen_hwnd = pygame.display.get_wm_info()["window"]
        set_window_transparency(self.screen_hwnd)
        set_window_topmost(self.screen_hwnd)
        self.screen.fill(self.transparent_color)
        pygame.display.flip()
        # 字体设置
        self.font = pygame.font.SysFont(['SimHei', 'Microsoft YaHei', 'Arial'], 24)
        
        # 创建UI组件 - 使用Inputbar替换原来的InputBox和Button
        self.inputbar = Inputbar(self.screen)
        
        # 弹幕列表
        self.danmakus = []
        
        # 网络设置
        self.host = host
        self.port = port
        self.connected = False
        
        # 线程控制
        self.running = True
        
        # 连接到服务器
        self.connect_to_server()
        
        # 启动接收消息线程
        self.receive_thread = threading.Thread(target=self.receive_messages)
        self.receive_thread.daemon = True
        self.receive_thread.start()



    def connect_to_server(self):
        """连接到服务器"""
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((self.host, self.port))
            self.connected = True
            print(f"已连接到服务器 {self.host}:{self.port}")
        except Exception as e:
            print(f"连接服务器失败: {e}")
            self.connected = False

    def discover_servers(self, timeout=5):
        """发现局域网中的弹幕服务器"""
        print("正在搜索局域网中的房间...")
        
        # 广播地址和端口
        broadcast_port = 12346  # 使用不同的端口进行发现
        
        # 创建UDP socket用于发现
        discover_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        discover_socket.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        discover_socket.settimeout(timeout)
        
        # 发送发现请求
        discovery_message = json.dumps({"type": "discovery", "request": "room_info"}).encode('utf-8')
        
        try:
            # 广播发现消息
            discover_socket.sendto(discovery_message, ('<broadcast>', broadcast_port))
            
            servers = []
            start_time = time.time()
            
            # 等待响应
            while time.time() - start_time < timeout:
                try:
                    data, addr = discover_socket.recvfrom(1024)
                    try:
                        response = json.loads(data.decode('utf-8'))
                        if response.get("type") == "room_info":
                            server_info = {
                                "name": response.get("room_name", "未知房间"),
                                "ip": addr[0],
                                "port": response.get("port", 12345)
                            }
                            if server_info not in servers:
                                servers.append(server_info)
                                print(f"发现房间: {server_info['name']} - {server_info['ip']}:{server_info['port']}")
                    except json.JSONDecodeError:
                        continue
                except socket.timeout:
                    break
            
            if not servers:
                print("未发现任何房间")
            return servers
            
        except Exception as e:
            print(f"搜索房间时出错: {e}")
            return []
        finally:
            discover_socket.close()

    def get_danmaku_params(self):
        """从Optionbar获取弹幕参数"""
        # 默认参数
        params = self.inputbar.optionbar.get_danmaku_params()

        
        return params

    def send_danmaku(self, text):
        """发送弹幕到服务器，同时添加到自己的弹幕列表"""
        if not self.connected or not text.strip():
            return False
            
        try:
            # 获取弹幕参数
            params = self.get_danmaku_params()
            
            # 生成随机位置
            y_pos = random.randint(30, self.height - 100)
            
            # 创建弹幕数据
            danmaku_data = {
                'text': text,
                'color': params['color'],
                'y': y_pos,
                'timestamp': time.time(),
                'x': self.width,  # 添加初始x位置
                'size': params['size'],
                'speed': params['speed']
            }
            
            # 先将弹幕添加到自己的列表，这样能立即看到
            self.danmakus.append(danmaku_data.copy())
            
            # 发送数据到服务器
            data_to_send = danmaku_data.copy()
            del data_to_send['x']  # 移除x坐标，由接收方自行设置
            data_str = json.dumps(data_to_send)
            data = data_str.encode('utf-8')
            length = len(data).to_bytes(4, byteorder='big')
            self.client_socket.sendall(length + data)
            
            return True
        except Exception as e:
            print(f"发送弹幕失败: {e}")
            self.connected = False
            return False

    def receive_messages(self):
        """接收服务器广播的消息"""
        while self.running and self.connected:
            try:
                # 先接收长度再接收内容
                data_length = self.client_socket.recv(4)
                if not data_length:
                    break
                    
                length = int.from_bytes(data_length, byteorder='big')
                data = self.client_socket.recv(length).decode('utf-8')
                
                if data:
                    # 解析弹幕数据
                    danmaku_data = json.loads(data)
                    # 转换颜色元组
                    danmaku_data['color'] = tuple(danmaku_data['color'])
                    # 添加初始x位置（屏幕右侧）
                    danmaku_data['x'] = self.width
                    # 如果没有size和speed字段，使用默认值
                    if 'size' not in danmaku_data:
                        danmaku_data['size'] = 24
                    if 'speed' not in danmaku_data:
                        danmaku_data['speed'] = 3.0
                    # 添加到弹幕列表
                    self.danmakus.append(danmaku_data)
                    
            except Exception as e:
                print(f"接收消息错误: {e}")
                self.connected = False
                break
                
        if not self.running:
            return
            
        # 如果断开连接，尝试重连
        print("与服务器断开连接，尝试重连...")
        while self.running:
            time.sleep(5)
            self.connect_to_server()
            if self.connected:
                print("重连成功")
                break

    def update_danmakus(self):
        """更新所有弹幕的位置"""
        current_time = time.time()
        # 过滤掉过期的弹幕
        self.danmakus = [d for d in self.danmakus if current_time - d['timestamp'] < 10]
        
        # 更新每个弹幕的位置
        for danmaku in self.danmakus[:]:  # 使用切片避免迭代中修改列表
            # 根据弹幕的大小创建字体
            font = pygame.font.SysFont(['SimHei', 'Microsoft YaHei', 'Arial'], danmaku.get('size', 24))
            # 计算文本宽度
            text_surface = font.render(danmaku['text'], True, danmaku['color'])
            text_width = text_surface.get_width()
            
            # 根据弹幕的速度移动弹幕
            speed = danmaku.get('speed', 3.0)
            danmaku['x'] -= speed
            
            # 如果弹幕完全移出屏幕，从列表中移除
            if danmaku['x'] + text_width < 0:
                try:
                    self.danmakus.remove(danmaku)
                except ValueError:
                    pass  # 已经被移除，忽略错误

    def draw(self):
        """绘制界面"""
        # 清屏
        self.screen.fill(self.transparent_color)
        
        # 绘制所有弹幕
        for danmaku in self.danmakus:
            # 根据弹幕的大小创建字体
            font = pygame.font.SysFont(['SimHei', 'Microsoft YaHei', 'Arial'], danmaku.get('size', 24))
            text_surface = font.render(danmaku['text'], False, danmaku['color'])
            self.screen.blit(text_surface, (danmaku['x'], danmaku['y']))
        
        # 绘制UI组件 - 使用inputbar绘制
        self.inputbar.draw()
        
        # 显示连接状态
        status_text = "已连接" if self.connected else "未连接"
        status_color = (0, 255, 0) if self.connected else (255, 0, 0)
        status_surface = self.font.render(status_text, True, status_color)
        self.screen.blit(status_surface, (10, 10))
        
        # 更新显示
        pygame.display.flip()

    def run(self):
        """运行客户端主循环"""
        clock = pygame.time.Clock()
        
        while self.running:
            # 处理事件
            for event in pygame.event.get():
                if event.type == QUIT:
                    self.running = False
                    break
                    
                # 处理inputbar事件
                self.inputbar.handle(event)
                
                # 检查发送按钮是否被点击或悬停
                if event.type == pygame.MOUSEMOTION or (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1):
                    self.inputbar.send_button.handle(event)
                    # 重新绘制按钮以更新悬停状态
                    self.inputbar.draw()
                    pygame.display.update(self.inputbar.send_button.rect)
                    
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.inputbar.send_button.is_clicked:
                        text = self.inputbar.input_box.get_text()
                        if text.strip():
                            self.send_danmaku(text)
                            self.inputbar.input_box.clear_text()

                if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                    text = self.inputbar.input_box.get_text()
                    if text.strip():
                        self.send_danmaku(text)
                        self.inputbar.input_box.clear_text()
            
            # 更新弹幕位置
            self.update_danmakus()
            
            # 绘制界面
            self.draw()
            
            # 控制帧率
            clock.tick(60)
        
        # 退出程序
        if self.client_socket:
            self.client_socket.close()
        pygame.quit()



def show_help():
    """显示帮助信息"""
    print("弹幕客户端命令:")
    print("  \33[4mconnect <ip地址>\033[m  - 连接到指定IP的房间")
    print("  \33[4msearch\033[m            - 搜索局域网中的房间")
    print("  \33[4mhelp\033[m              - 显示帮助信息")
    print("  \33[4mquit\033[m              - 退出程序")
    print("  \33[4mmore\033[m              - 查看信息捏(●'_'●)")
    print()

def show_more():
    print("_____________________")
    print("版本: 1.0.0 (2025/9/14)")
    print("作者:\33[38;2;61;133;255m cc\33[m")
    print("Github: \33[38;2;61;133;255mhttps://github.com/0x01-0x01/\33[m")
    print("还有很多恶行bug,燃尽了 T_T")
    print("_____________________")

def main():
    """主函数，处理命令行参数"""

    good_show()

    print("欢迎使用\33[4m\33[38;2;26;210;189mTable_danmaku\33[m")
    print("输入 \33[4mhelp\33[m 可查看命令哦")
    print()
    
    client = None
    
    while True:
        try:
            command = input("\33[38;2;61;133;255m>>> \33[m").strip()
            
            if not command:
                continue
                
            parts = command.split()
            cmd = parts[0].lower()
            
            if cmd == 'quit':
                print("感谢使用^_^")
                break
            elif cmd == 'help':
                show_help()
            elif cmd == 'connect':
                if len(parts) < 2:
                    print("用法: connect <ip地址>")
                    continue
                    
                ip = parts[1]
                if client is None:
                    client = DanmakuClient(host=ip)
                else:
                    client.host = ip
                    client.connect_to_server()
                    
                # 启动图形界面
                client.run()
            elif cmd == 'search':
                if client is None:
                    client = DanmakuClient()
                servers = client.discover_servers()
                if servers:
                    print("\n找到以下房间:")
                    print("-"*40)
                    for i, server in enumerate(servers):
                        
                        print(f"  {i+1}. \33[38;2;253;223;20{server['name']} - \33[38;2;23;217;182m{server['ip']}\33[m:{server['port']}")
                    print("-"*40)
            
            elif cmd == "more":
                show_more()

            else:
                print(f"我不认识这个命令哦: {cmd} ~_~")
        except KeyboardInterrupt:
            print("\n程序被用户中断")
            break
        except Exception as e:
            print(f"发生错误: {e}")

if __name__ == "__main__":
    main()
