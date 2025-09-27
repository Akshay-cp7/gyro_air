import socket
import json
import sys
import ctypes
import time
import threading
import os
from tkinter import *
from tkinter import messagebox, ttk
import tkinter.font as font

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    
    return os.path.join(base_path, relative_path)

# Windows API constants
MOUSEEVENTF_MOVE = 0x0001
MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004
MOUSEEVENTF_RIGHTDOWN = 0x0008
MOUSEEVENTF_RIGHTUP = 0x0010
MOUSEEVENTF_WHEEL = 0x0800
KEYEVENTF_KEYDOWN = 0x0000
KEYEVENTF_KEYUP = 0x0002
user32 = ctypes.windll.user32

class OptimizedMouseController:
    def __init__(self):
        self.left_pressed = False
        self.right_pressed = False
        self.accumulated_dx = 0.0
        self.accumulated_dy = 0.0
        self.last_move_time = time.perf_counter()
        
        try:
            ctypes.windll.kernel32.SetPriorityClass(
                ctypes.windll.kernel32.GetCurrentProcess(), 0x00000080)
        except Exception:
            pass
            
    def move_mouse(self, dx, dy, speed=1.0):
        try:
            self.accumulated_dx += dx * speed
            self.accumulated_dy += dy * speed
            
            current_time = time.perf_counter()
            time_diff = current_time - self.last_move_time
            
            if (abs(self.accumulated_dx) >= 1.0 or abs(self.accumulated_dy) >= 1.0 
                or time_diff >= 0.008):
                move_dx = int(self.accumulated_dx)
                move_dy = int(self.accumulated_dy)
                
                move_dx = max(-50, min(50, move_dx))
                move_dy = max(-50, min(50, move_dy))
                
                if move_dx or move_dy:
                    user32.mouse_event(MOUSEEVENTF_MOVE, move_dx, move_dy, 0, 0)
                
                self.accumulated_dx -= move_dx
                self.accumulated_dy -= move_dy
                self.last_move_time = current_time
                
        except Exception as e:
            print(f"Error moving mouse: {e}")
            
    def left_click(self):
        try:
            user32.mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
            user32.mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
        except Exception as e:
            print(f"Error left clicking: {e}")
            
    def right_click(self):
        try:
            user32.mouse_event(MOUSEEVENTF_RIGHTDOWN, 0, 0, 0, 0)
            user32.mouse_event(MOUSEEVENTF_RIGHTUP, 0, 0, 0, 0)
        except Exception as e:
            print(f"Error right clicking: {e}")
            
    def left_press(self):
        try:
            if not self.left_pressed:
                user32.mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
                self.left_pressed = True
        except Exception as e:
            print(f"Error pressing left button: {e}")
            
    def left_release(self):
        try:
            if self.left_pressed:
                user32.mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
                self.left_pressed = False
        except Exception as e:
            print(f"Error releasing left button: {e}")
            
    def scroll(self, delta):
        try:
            wheel_delta = int(delta * 120)
            user32.mouse_event(MOUSEEVENTF_WHEEL, 0, 0, wheel_delta, 0)
        except Exception as e:
            print(f"Error scrolling: {e}")
            
    def release_all(self):
        try:
            if self.left_pressed:
                user32.mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
                self.left_pressed = False
        except Exception:
            pass

class KeyboardController:
    def __init__(self):
        # Enhanced key mapping with all necessary keys
        self.key_map = {
            # Basic keys
            'backspace': 0x08, 'tab': 0x09, 'enter': 0x0D, 'return': 0x0D,
            'shift': 0x10, 'ctrl': 0x11, 'control': 0x11, 'alt': 0x12,
            'escape': 0x1B, 'esc': 0x1B, 'space': 0x20,
            
            # Arrow keys
            'left': 0x25, 'up': 0x26, 'right': 0x27, 'down': 0x28,
            
            # Navigation keys
            'home': 0x24, 'end': 0x23, 'pageup': 0x21, 'pagedown': 0x22,
            'page_up': 0x21, 'page_down': 0x22, 'delete': 0x2E,
            
            # Function keys
            'f1': 0x70, 'f2': 0x71, 'f3': 0x72, 'f4': 0x73,
            'f5': 0x74, 'f6': 0x75, 'f7': 0x76, 'f8': 0x77,
            'f9': 0x78, 'f10': 0x79, 'f11': 0x7A, 'f12': 0x7B,
            
            # Windows key
            'win': 0x5B, 'windows': 0x5B, 'cmd': 0x5B,
            
            # Number keys for combinations
            '0': 0x30, '1': 0x31, '2': 0x32, '3': 0x33, '4': 0x34,
            '5': 0x35, '6': 0x36, '7': 0x37, '8': 0x38, '9': 0x39,
            
            # Letter keys for combinations
            'a': 0x41, 'b': 0x42, 'c': 0x43, 'd': 0x44, 'e': 0x45,
            'f': 0x46, 'g': 0x47, 'h': 0x48, 'i': 0x49, 'j': 0x4A,
            'k': 0x4B, 'l': 0x4C, 'm': 0x4D, 'n': 0x4E, 'o': 0x4F,
            'p': 0x50, 'q': 0x51, 'r': 0x52, 's': 0x53, 't': 0x54,
            'u': 0x55, 'v': 0x56, 'w': 0x57, 'x': 0x58, 'y': 0x59, 'z': 0x5A,
        }
        
    def send_text(self, text):
        """Send text character by character"""
        try:
            for char in text:
                vk = ctypes.windll.user32.VkKeyScanW(ord(char))
                if vk != -1:
                    key_code = vk & 0xFF
                    shift_state = (vk >> 8) & 0xFF
                    
                    if shift_state & 1:  # Shift needed
                        user32.keybd_event(0x10, 0, KEYEVENTF_KEYDOWN, 0)
                    
                    user32.keybd_event(key_code, 0, KEYEVENTF_KEYDOWN, 0)
                    user32.keybd_event(key_code, 0, KEYEVENTF_KEYUP, 0)
                    
                    if shift_state & 1:
                        user32.keybd_event(0x10, 0, KEYEVENTF_KEYUP, 0)
                    
                    time.sleep(0.01)
        except Exception as e:
            print(f"Error sending text: {e}")
            
    def send_key_combination(self, key_string):
        """Handle key combinations like 'ctrl+c', 'alt+tab', etc."""
        try:
            print(f"Processing key combination: {key_string}")
            
            # Parse key combination
            if '+' in key_string:
                parts = [part.strip().lower() for part in key_string.split('+')]
                modifiers = []
                main_key = None
                
                for part in parts:
                    if part in ['ctrl', 'control']:
                        modifiers.append(0x11)  # VK_CONTROL
                    elif part in ['alt']:
                        modifiers.append(0x12)  # VK_MENU
                    elif part in ['shift']:
                        modifiers.append(0x10)  # VK_SHIFT
                    elif part in ['win', 'windows', 'cmd']:
                        modifiers.append(0x5B)  # VK_LWIN
                    else:
                        # This is the main key
                        main_key = part
                
                # Press modifier keys
                for mod in modifiers:
                    user32.keybd_event(mod, 0, KEYEVENTF_KEYDOWN, 0)
                
                # Press main key
                if main_key:
                    if main_key in self.key_map:
                        key_code = self.key_map[main_key]
                        user32.keybd_event(key_code, 0, KEYEVENTF_KEYDOWN, 0)
                        time.sleep(0.02)  # Small delay
                        user32.keybd_event(key_code, 0, KEYEVENTF_KEYUP, 0)
                    else:
                        print(f"Unknown main key: {main_key}")
                
                # Release modifier keys (in reverse order)
                for mod in reversed(modifiers):
                    user32.keybd_event(mod, 0, KEYEVENTF_KEYUP, 0)
                
                print(f"Executed: {key_string}")
                
            else:
                # Single key press
                self.send_single_key(key_string.lower())
                
        except Exception as e:
            print(f"Error sending key combination '{key_string}': {e}")
            
    def send_single_key(self, key_name):
        """Send a single key press"""
        try:
            key_name = key_name.lower().strip()
            if key_name in self.key_map:
                key_code = self.key_map[key_name]
                user32.keybd_event(key_code, 0, KEYEVENTF_KEYDOWN, 0)
                time.sleep(0.02)
                user32.keybd_event(key_code, 0, KEYEVENTF_KEYUP, 0)
                print(f"Single key pressed: {key_name}")
            else:
                print(f"Unknown key: {key_name}")
        except Exception as e:
            print(f"Error sending single key '{key_name}': {e}")

class DarkPurpleAirMouseClient:
    def __init__(self):
        self.root = Tk()
        self.setup_window()
        
        self.mouse_controller = OptimizedMouseController()
        self.keyboard_controller = KeyboardController()
        
        self.client_socket = None
        self.is_connected = False
        self.connection_thread = None
        
        self.commands_received = 0
        self.mouse_commands = 0
        self.keyboard_commands = 0
        
        self.setup_styles()
        self.setup_gui()
        
    def setup_window(self):
        self.root.title("GyroAir PC Mouse & Keyboard")
        self.root.geometry("520x400")
        self.root.resizable(False, False)
        self.root.configure(bg="#1a1a2e")
        
        # Set window icon (works for both development and PyInstaller)
        try:
            icon_path = resource_path("logo.ico")
            self.root.iconbitmap(icon_path)
        except Exception as e:
            print(f"Could not load icon: {e}")
        
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (520 // 2)
        y = (self.root.winfo_screenheight() // 2) - (400 // 2)
        self.root.geometry(f"520x400+{x}+{y}")
        
    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        bg_dark = "#1a1a2e"
        card_bg = "#16213e"
        purple_primary = "#9d4edd"
        purple_light = "#c77dff"
        text_muted = "#a8b2d1"
        
        style.configure('Title.TLabel', 
                       font=('Segoe UI', 22, 'bold'),
                       background=bg_dark,
                       foreground=purple_light)
        
        style.configure('Heading.TLabel',
                       font=('Segoe UI', 13, 'bold'),
                       background=card_bg,
                       foreground=purple_primary)
        
        style.configure('Info.TLabel',
                       font=('Segoe UI', 10),
                       background=card_bg,
                       foreground=text_muted)
        
        style.configure('Status.TLabel',
                       font=('Segoe UI', 11, 'bold'),
                       background=card_bg)
        
        style.configure('Connect.TButton',
                       font=('Segoe UI', 12, 'bold'),
                       padding=(25, 12),
                       relief='flat',
                       borderwidth=0,
                       focuscolor='none')
        
        style.map('Connect.TButton',
                 background=[('active', purple_light),
                            ('!active', purple_primary)],
                 foreground=[('active', '#ffffff'),
                            ('!active', '#ffffff')])
        
        style.configure('Disconnect.TButton',
                       font=('Segoe UI', 12, 'bold'),
                       padding=(25, 12),
                       relief='flat',
                       borderwidth=0,
                       focuscolor='none')
        
        style.map('Disconnect.TButton',
                 background=[('active', '#e63946'),
                            ('!active', '#d62828')],
                 foreground=[('active', '#ffffff'),
                            ('!active', '#ffffff')])
                            
    def get_local_ip(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(('8.8.8.8', 80))
            local_ip = s.getsockname()[0]
            s.close()
            return local_ip
        except Exception:
            return "127.0.0.1"
            
    def setup_gui(self):
        # Main container
        main_frame = Frame(self.root, bg="#1a1a2e")
        main_frame.pack(fill=BOTH, expand=True, padx=30, pady=25)
        
        # Title
        title_frame = Frame(main_frame, bg="#1a1a2e")
        title_frame.pack(pady=(0, 25))
        
        title_label = ttk.Label(title_frame, text="GyroAir PC Mouse & Keyboard", style='Title.TLabel')
        title_label.pack()
        
        # Connection section
        conn_frame = Frame(main_frame, bg="#16213e", relief=FLAT)
        conn_frame.pack(fill=X, pady=(0, 20))
        conn_frame.configure(highlightbackground="#9d4edd", highlightthickness=1)
        
        conn_inner = Frame(conn_frame, bg="#16213e")
        conn_inner.pack(fill=BOTH, expand=True, padx=25, pady=20)
        
        ttk.Label(conn_inner, text="Connection Details", style='Heading.TLabel').pack(anchor=W, pady=(0, 15))
        
        # IP Address field
        ip_frame = Frame(conn_inner, bg="#16213e")
        ip_frame.pack(fill=X, pady=(0, 12))
        
        ttk.Label(ip_frame, text="Server IP :", style='Info.TLabel').pack(anchor=W, pady=(0, 5))
        self.ip_var = StringVar(value="")
        ip_entry = Entry(ip_frame, textvariable=self.ip_var, font=('Segoe UI', 11), 
                        relief=FLAT, bd=0, bg="#0f172a", fg="#e0e1dd", 
                        insertbackground="#9d4edd", selectbackground="#9d4edd")
        ip_entry.pack(fill=X, ipady=10, pady=2)
        
        # Port field with connect button
        port_frame = Frame(conn_inner, bg="#16213e")
        port_frame.pack(fill=X)
        
        ttk.Label(port_frame, text="Port:", style='Info.TLabel').pack(anchor=W, pady=(0, 5))
        
        port_input_frame = Frame(port_frame, bg="#16213e")
        port_input_frame.pack(fill=X, pady=2)
        
        self.port_var = StringVar(value="12345")
        port_entry = Entry(port_input_frame, textvariable=self.port_var, font=('Segoe UI', 11),
                          relief=FLAT, bd=0, bg="#0f172a", fg="#e0e1dd", width=15,
                          insertbackground="#9d4edd", selectbackground="#9d4edd")
        port_entry.pack(side=LEFT, ipady=10)
        
        self.connect_btn = ttk.Button(port_input_frame, text="Connect", 
                                     command=self.toggle_connection, 
                                     style='Connect.TButton')
        self.connect_btn.pack(side=RIGHT, padx=(15, 0))
        
        # Status section
        status_frame = Frame(main_frame, bg="#16213e", relief=FLAT)
        status_frame.pack(fill=X, pady=(0, 20))
        status_frame.configure(highlightbackground="#9d4edd", highlightthickness=1)
        
        status_inner = Frame(status_frame, bg="#16213e")
        status_inner.pack(fill=BOTH, expand=True, padx=25, pady=20)
        
        ttk.Label(status_inner, text="Status", style='Heading.TLabel').pack(anchor=W, pady=(0, 10))
        
        self.status_var = StringVar(value="Disconnected")
        self.status_label = ttk.Label(status_inner, textvariable=self.status_var, 
                                     style='Status.TLabel', foreground="#ff6b6b")
        self.status_label.pack(anchor=W, pady=(0, 10))
        
        local_ip = self.get_local_ip()
        ttk.Label(status_inner, text=f"Your IP: {local_ip}", 
                 style='Info.TLabel').pack(anchor=W)
        
        # Stats section
        stats_frame = Frame(main_frame, bg="#16213e", relief=FLAT)
        stats_frame.pack(fill=X)
        stats_frame.configure(highlightbackground="#9d4edd", highlightthickness=1)
        
        stats_inner = Frame(stats_frame, bg="#16213e")
        stats_inner.pack(fill=BOTH, expand=True, padx=25, pady=20)
        
        ttk.Label(stats_inner, text="Statistics", style='Heading.TLabel').pack(anchor=W, pady=(0, 10))
        
        self.stats_var = StringVar(value="Commands: 0 | Mouse: 0 | Keyboard: 0")
        ttk.Label(stats_inner, textvariable=self.stats_var, style='Info.TLabel').pack(anchor=W)
        
    def toggle_connection(self):
        if self.is_connected:
            self.disconnect()
        else:
            self.connect()
            
    def connect(self):
        phone_ip = self.ip_var.get().strip()
        try:
            port = int(self.port_var.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Port must be a valid number")
            return
            
        if not phone_ip:
            messagebox.showerror("Error", "Please enter the Server IP address")
            return
            
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            self.client_socket.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 8192)
            self.client_socket.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 8192)
            self.client_socket.settimeout(10)
            
            self.client_socket.connect((phone_ip, port))
            self.client_socket.settimeout(0.001)
            
            self.is_connected = True
            self.status_var.set(f"Connected to {phone_ip}:{port}")
            self.status_label.configure(foreground="#51cf66")
            
            self.connect_btn.configure(text="Disconnect", style='Disconnect.TButton')
            
            self.commands_received = 0
            self.mouse_commands = 0
            self.keyboard_commands = 0
            self.update_stats()
            
            self.connection_thread = threading.Thread(target=self.listen_for_commands, daemon=True)
            self.connection_thread.start()
            
        except socket.timeout:
            messagebox.showerror("Connection Error", 
                               "Connection timed out. Make sure the GyroAir app is running on your phone.")
        except ConnectionRefusedError:
            messagebox.showerror("Connection Error", 
                               "Connection refused. Check if the GyroAir app is running and the IP/port are correct.")
        except Exception as e:
            messagebox.showerror("Connection Error", f"Failed to connect: {str(e)}")
            
    def disconnect(self):
        self.is_connected = False
        self.mouse_controller.release_all()
        
        if self.client_socket:
            try:
                self.client_socket.close()
            except Exception:
                pass
            self.client_socket = None
        
        self.status_var.set("Disconnected")
        self.status_label.configure(foreground="#ff6b6b")
        self.connect_btn.configure(text="Connect", style='Connect.TButton')
        
    def update_stats(self):
        self.stats_var.set(f"Commands: {self.commands_received} | "
                          f"Mouse: {self.mouse_commands} | "
                          f"Keyboard: {self.keyboard_commands}")
                          
    def listen_for_commands(self):
        buffer = ""
        try:
            while self.is_connected and self.client_socket:
                try:
                    data = self.client_socket.recv(512).decode("utf-8")
                    if not data:
                        break
                    
                    buffer += data
                    
                    while "\n" in buffer:
                        line, buffer = buffer.split("\n", 1)
                        if line.strip():
                            self.process_command(line.strip())
                    
                    if self.commands_received % 50 == 0:
                        self.root.after_idle(self.update_stats)
                        
                except socket.timeout:
                    continue
                except Exception as e:
                    print(f"Error receiving data: {e}")
                    break
                    
        finally:
            if self.is_connected:
                self.root.after(0, self.disconnect)
                
    def process_command(self, command_str):
        try:
            command = json.loads(command_str)
            command_type = command.get("type")
            
            self.commands_received += 1
            
            # Handle key_press commands
            if command_type == "key_press":
                key = command.get("key", "")
                print(f"Received key_press command: {key}")
                self.keyboard_controller.send_key_combination(key)
                self.keyboard_commands += 1
                
            elif command_type == "keyboard_text":
                text = command.get("text", "")
                print(f"Received keyboard_text command: {text}")
                self.keyboard_controller.send_text(text)
                self.keyboard_commands += 1
                
            elif command_type == "keyboard_key":
                key = command.get("key", "")
                print(f"Received keyboard_key command: {key}")
                self.keyboard_controller.send_single_key(key)
                self.keyboard_commands += 1
                
            elif command_type == "mouse_move":
                dx = command.get("dx", 0)
                dy = command.get("dy", 0)
                speed = command.get("speed", 1.0)
                self.mouse_controller.move_mouse(dx, dy, speed)
                self.mouse_commands += 1
                
            elif command_type == "left_click":
                self.mouse_controller.left_click()
                self.mouse_commands += 1
                
            elif command_type == "right_click":
                self.mouse_controller.right_click()
                self.mouse_commands += 1
                
            elif command_type == "left_press":
                self.mouse_controller.left_press()
                self.mouse_commands += 1
                
            elif command_type == "left_release":
                self.mouse_controller.left_release()
                self.mouse_commands += 1
                
            elif command_type == "scroll":
                delta = command.get("delta", 0)
                self.mouse_controller.scroll(delta)
                self.mouse_commands += 1
                
        except json.JSONDecodeError as e:
            print(f"JSON parse error: {e}")
        except Exception as e:
            print(f"Error processing command: {e}")
            
    def on_closing(self):
        if self.is_connected:
            self.disconnect()
        self.root.destroy()
        
    def run(self):
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()

def main():
    if sys.platform != "win32":
        print("This application is Windows-only.")
        return
    
    try:
        app = DarkPurpleAirMouseClient()
        app.run()
    except Exception as e:
        print(f"Failed to start application: {e}")

if __name__ == "__main__":
    main()
