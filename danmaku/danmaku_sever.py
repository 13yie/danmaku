import socket
import threading
import json
import time

class DanmakuServer:
    def __init__(self, host='0.0.0.0', port=12345, room_name="默认房间"):
        self.host = host
        self.port = port
        self.room_name = room_name
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.clients = []
        self.lock = threading.Lock()
        self.running = True

    def start(self):
        try:
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            
            # 启动发现服务线程
            discovery_thread = threading.Thread(target=self.handle_discovery)
            discovery_thread.daemon = True
            discovery_thread.start()
            
            print(f"服务器启动，监听 {self.host}:{self.port}")
            print(f"房间名称: {self.room_name}")
            
            # 启动接受客户端连接的线程
            accept_thread = threading.Thread(target=self.accept_connections)
            accept_thread.daemon = True
            accept_thread.start()
            
            # 等待关闭命令
            while self.running:
                cmd = input("输入 'quit' 关闭服务器: ")
                if cmd.lower() == 'quit':
                    self.running = False
                    break
                time.sleep(1)
                
        except Exception as e:
            print(f"服务器错误: {e}")
        finally:
            self.shutdown()

    def handle_discovery(self):
        """处理房间发现请求"""
        discovery_port = 12346
        discovery_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        discovery_socket.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        discovery_socket.bind(('', discovery_port))
        
        while self.running:
            try:
                data, addr = discovery_socket.recvfrom(1024)
                try:
                    request = json.loads(data.decode('utf-8'))
                    if request.get("type") == "discovery" and request.get("request") == "room_info":
                        # 发送房间信息响应
                        response = {
                            "type": "room_info",
                            "room_name": self.room_name,
                            "port": self.port
                        }
                        response_data = json.dumps(response).encode('utf-8')
                        discovery_socket.sendto(response_data, addr)
                except json.JSONDecodeError:
                    continue
            except Exception as e:
                if self.running:
                    continue
                break

    def accept_connections(self):
        while self.running:
            try:
                client_socket, client_address = self.server_socket.accept()
                print(f"新连接: {client_address}")
                
                with self.lock:
                    self.clients.append(client_socket)
                
                # 为每个客户端创建一个处理线程
                client_thread = threading.Thread(
                    target=self.handle_client, 
                    args=(client_socket, client_address)
                )
                client_thread.daemon = True
                client_thread.start()
            except Exception as e:
                if self.running:
                    print(f"接受连接错误: {e}")
                break

    def handle_client(self, client_socket, client_address):
        try:
            while self.running:
                # 接收数据，先接收长度再接收内容
                data_length = client_socket.recv(4)
                if not data_length:
                    break
                    
                length = int.from_bytes(data_length, byteorder='big')
                data = client_socket.recv(length).decode('utf-8')
                
                if not data:
                    break
                    
                print(f"来自 {client_address} 的消息: {data}")
                self.broadcast(data, client_socket)
                
        except Exception as e:
            print(f"客户端 {client_address} 错误: {e}")
        finally:
            print(f"客户端 {client_address} 断开连接")
            with self.lock:
                if client_socket in self.clients:
                    self.clients.remove(client_socket)
            client_socket.close()

    def broadcast(self, message, sender_socket=None):
        """将消息广播给所有客户端，可选排除发送者"""
        with self.lock:
            for client in self.clients:
                if client != sender_socket:
                    try:
                        # 先发送消息长度，再发送消息内容
                        data = message.encode('utf-8')
                        length = len(data).to_bytes(4, byteorder='big')
                        client.sendall(length + data)
                    except Exception as e:
                        print(f"广播错误: {e}")
                        # 移除无法发送的客户端
                        if client in self.clients:
                            self.clients.remove(client)
                        client.close()

    def shutdown(self):
        print("关闭服务器...")
        with self.lock:
            for client in self.clients:
                try:
                    client.close()
                except Exception as e:
                    print(f"关闭客户端错误: {e}")
        self.server_socket.close()
        print("服务器已关闭")

if __name__ == "__main__":
    name = input("请输入房间名: ")
    server = DanmakuServer(room_name=name)
    server.start()
