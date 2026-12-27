import sublime
import sublime_plugin
import http.server
import threading
import json
import os
import re

# ================= 配置区 =================
PORT = 12345  # 需在浏览器 Competitive Companion 的 Custom ports 中添加此端口
FALLBACK_DIR = os.path.expanduser("~")  # 窗口没开任何文件夹/文件时的兜底路径
# ==========================================

server = None
server_thread = None

def sanitize_filename(name):
    name = re.sub(r'[\\/*?:"<>|]', '', name)
    return name.strip().replace(' ', '_')

def get_target_dir(window):
    if not window:
        return FALLBACK_DIR
    # 1. 优先使用侧边栏当前打开的第一个文件夹
    folders = window.folders()
    if folders:
        return folders[0]
    # 2. 没开文件夹时，使用当前激活文件所在的目录
    view = window.active_view()
    if view and view.file_name():
        return os.path.dirname(view.file_name())
    # 3. 兜底路径
    return FALLBACK_DIR

def cf_source():
    # 每次导入重新读取，修改 cf 后无需重启。备用模板用 .txt 避免重复注册。
    for resource in ("Packages/User/snippet.sublime-snippet",
                     "Packages/AutoCPH/cf.sublime-snippet.txt"):
        try:
            xml = sublime.load_resource(resource)
        except OSError:
            continue
        if not re.search(r"<tabTrigger>\s*cf\s*</tabTrigger>", xml):
            continue
        match = re.search(r"<content>\s*<!\[CDATA\[(.*?)\]\]>\s*</content>", xml, re.S)
        if match:
            body = match.group(1).replace("\r\n", "\n").strip("\r\n")
            # 展开普通数字占位符和简单默认值，避免将光标标记写进源码。
            return re.sub(r"\$\d+|\$\{\d+(?::([^{}]*))?\}",
                          lambda m: m.group(1) or "", body) + "\n"
    raise ValueError("AutoCPH: missing cf template")


class CPHHandler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get('Content-Length', 0))
        data = json.loads(self.rfile.read(length).decode('utf-8'))

        def create_and_open():
            window = sublime.active_window()
            target_dir = get_target_dir(window)
            os.makedirs(target_dir, exist_ok=True)

            safe_name = sanitize_filename(data.get('name', 'solution'))
            cpp_path = os.path.join(target_dir, safe_name + ".cpp")
            tests_path = cpp_path + "__tests"

            # 独占创建，重复导入保留已有源码。
            if not os.path.exists(cpp_path):
                source = cf_source()
                try:
                    with open(cpp_path, "x", encoding="utf-8") as f:
                        f.write(source)
                except FileExistsError:
                    pass

            # 2. 生成 FastOlympicCoding 识别的样例文件
            foc_tests = [
                {"test": t["input"], "correct_answers": [t["output"].strip()]}
                for t in data.get("tests", [])
            ]
            with open(tests_path, 'w', encoding='utf-8') as f:
                json.dump(foc_tests, f, indent=2)

            # 3. 在 Sublime 中打开文件
            if window:
                window.open_file(cpp_path)
                sublime.status_message("AutoCPH: 已导入 " + cpp_path)

        # 切回主线程安全获取当前窗口路径并执行创建
        sublime.set_timeout(create_and_open, 0)

        self.send_response(200)
        self.end_headers()

    def log_message(self, format, *args):
        pass

class ReusableHTTPServer(http.server.HTTPServer):
    allow_reuse_address = True

def plugin_loaded():
    global server, server_thread
    try:
        server = ReusableHTTPServer(('127.0.0.1', PORT), CPHHandler)
        server_thread = threading.Thread(target=server.serve_forever, daemon=True)
        server_thread.start()
        print("AutoCPH: 正在监听端口", PORT)
    except Exception as e:
        print("AutoCPH 启动失败:", e)

def plugin_unloaded():
    global server
    if server:
        server.shutdown()
        server.server_close()
        server = None
        print("AutoCPH: 已停止监听")