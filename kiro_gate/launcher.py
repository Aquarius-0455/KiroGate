"""
KiroGate 启动器 - 端口配置 UI
使用 customtkinter 创建现代化启动配置界面
"""
import sys
import socket
import json
import webbrowser
import threading
from pathlib import Path


def get_config_path() -> Path:
    """获取配置文件路径"""
    if sys.platform == "win32":
        config_dir = Path.home() / "AppData" / "Local" / "KiroGate"
    else:
        config_dir = Path.home() / ".config" / "kiro-gate"
    config_dir.mkdir(parents=True, exist_ok=True)
    return config_dir / "launcher.json"


def load_config() -> dict:
    """加载启动器配置"""
    config_path = get_config_path()
    if config_path.exists():
        try:
            return json.loads(config_path.read_text(encoding="utf-8"))
        except:
            pass
    return {"port": 8080, "remember_port": True, "auto_open_browser": True, "language": "zh"}


def save_config(config: dict):
    """保存启动器配置"""
    config_path = get_config_path()
    config_path.write_text(json.dumps(config, indent=2), encoding="utf-8")


def check_port_available(port: int) -> bool:
    """检查端口是否可用"""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(1)
            s.bind(("0.0.0.0", port))
            return True
    except OSError:
        return False


def launch_with_ui():
    """显示端口配置 UI 并启动服务器"""
    try:
        import customtkinter as ctk
    except ImportError:
        # customtkinter 不可用，尝试 tkinter
        try:
            import tkinter as tk
            from tkinter import ttk
            print("[!] customtkinter 不可用，使用传统 tkinter")
            _launch_with_tkinter()
            return
        except ImportError:
            print("[!] GUI 库不可用，使用默认端口 8080 启动")
            from kiro_gate.main import run
            run(8080)
            return

    config = load_config()

    # 设置主题
    ctk.set_appearance_mode("system")  # 跟随系统
    ctk.set_default_color_theme("blue")

    # 创建主窗口
    root = ctk.CTk()
    root.title("KiroGate")
    root.resizable(False, False)

    # 设置窗口大小和位置（居中）
    window_width = 420
    window_height = 480
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = (screen_width - window_width) // 2
    y = (screen_height - window_height) // 2
    root.geometry(f"{window_width}x{window_height}+{x}+{y}")

    # 主框架
    main_frame = ctk.CTkFrame(root, fg_color="transparent")
    main_frame.pack(fill="both", expand=True, padx=30, pady=25)

    # Logo/标题区域 - 紧凑布局
    title_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
    title_frame.pack(fill="x", pady=(0, 15))

    # 标题行：标题 + 版本
    title_row = ctk.CTkFrame(title_frame, fg_color="transparent")
    title_row.pack()

    title_label = ctk.CTkLabel(
        title_row,
        text="⚡ KiroGate",
        font=ctk.CTkFont(size=24, weight="bold")
    )
    title_label.pack(side="left")

    version_label = ctk.CTkLabel(
        title_row,
        text="v2.12.51522",
        font=ctk.CTkFont(size=10),
        text_color="gray"
    )
    version_label.pack(side="left", padx=(8, 0), pady=(6, 0))

    # 副标题
    subtitle_label = ctk.CTkLabel(
        title_frame,
        text="Claude API Proxy",
        font=ctk.CTkFont(size=11),
        text_color="gray"
    )
    subtitle_label.pack(pady=(0, 0))

    # 端口设置区域
    port_frame = ctk.CTkFrame(main_frame)
    port_frame.pack(fill="x", pady=8)

    port_inner = ctk.CTkFrame(port_frame, fg_color="transparent")
    port_inner.pack(fill="x", padx=15, pady=10)

    port_label = ctk.CTkLabel(
        port_inner,
        text="端口 Port",
        font=ctk.CTkFont(size=13, weight="bold")
    )
    port_label.pack(anchor="w")

    port_input_frame = ctk.CTkFrame(port_inner, fg_color="transparent")
    port_input_frame.pack(fill="x", pady=(6, 0))

    port_var = ctk.StringVar(value=str(config.get("port", 8080)))
    port_entry = ctk.CTkEntry(
        port_input_frame,
        textvariable=port_var,
        width=90,
        height=32,
        justify="center",
        font=ctk.CTkFont(size=13)
    )
    port_entry.pack(side="left")

    # 快捷端口按钮 - 不同颜色（实心浅色背景，无边框）
    quick_ports = [
        (8080, "#dbeafe", "#3b82f6", "#bfdbfe"),  # 蓝色：浅蓝背景、蓝字、hover
        (8000, "#d1fae5", "#059669", "#a7f3d0"),  # 绿色：浅绿背景、绿字、hover
        (3000, "#fef3c7", "#d97706", "#fde68a"),  # 橙色：浅橙背景、橙字、hover
        (9000, "#ede9fe", "#7c3aed", "#ddd6fe"),  # 紫色：浅紫背景、紫字、hover
    ]
    for qp, bg, text_col, hover in quick_ports:
        btn = ctk.CTkButton(
            port_input_frame,
            text=str(qp),
            width=50,
            height=32,
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color=bg,
            border_width=0,
            text_color=text_col,
            hover_color=hover,
            command=lambda p=qp: port_var.set(str(p))
        )
        btn.pack(side="left", padx=(6, 0))

    # 状态标签
    status_var = ctk.StringVar(value="")
    status_label = ctk.CTkLabel(
        port_inner,
        textvariable=status_var,
        font=ctk.CTkFont(size=11)
    )
    status_label.pack(anchor="w", pady=(6, 0))

    # 选项区域 - 使用卡片样式
    options_frame = ctk.CTkFrame(main_frame)
    options_frame.pack(fill="x", pady=10)

    options_label = ctk.CTkLabel(
        options_frame,
        text="选项 Options",
        font=ctk.CTkFont(size=14, weight="bold")
    )
    options_label.pack(anchor="w", padx=15, pady=(12, 8))

    remember_var = ctk.BooleanVar(value=config.get("remember_port", True))
    remember_check = ctk.CTkCheckBox(
        options_frame,
        text="记住端口 Remember port",
        variable=remember_var,
        font=ctk.CTkFont(size=12),
        checkbox_width=18,
        checkbox_height=18
    )
    remember_check.pack(anchor="w", padx=15, pady=4)

    browser_var = ctk.BooleanVar(value=config.get("auto_open_browser", True))
    browser_check = ctk.CTkCheckBox(
        options_frame,
        text="自动打开浏览器 Auto open browser",
        variable=browser_var,
        font=ctk.CTkFont(size=12),
        checkbox_width=18,
        checkbox_height=18
    )
    browser_check.pack(anchor="w", padx=15, pady=4)

    # 语言选择
    lang_row = ctk.CTkFrame(options_frame, fg_color="transparent")
    lang_row.pack(anchor="w", padx=15, pady=(8, 12))

    lang_label = ctk.CTkLabel(
        lang_row,
        text="语言 Language:",
        font=ctk.CTkFont(size=13)
    )
    lang_label.pack(side="left")

    lang_var = ctk.StringVar(value="zh - 中文" if config.get("language", "zh") == "zh" else "en - English")
    lang_combo = ctk.CTkComboBox(
        lang_row,
        variable=lang_var,
        values=["zh - 中文", "en - English"],
        width=140,
        height=28
    )
    lang_combo.pack(side="left", padx=10)

    # 结果存储
    result = {"port": None, "auto_open": False, "language": "zh"}

    def validate_and_check():
        """验证端口并检查可用性"""
        try:
            port = int(port_var.get())
            if port < 1024 or port > 65535:
                status_var.set("❌ 端口范围 1024-65535")
                status_label.configure(text_color="#e74c3c")
                return None

            if not check_port_available(port):
                status_var.set(f"❌ 端口 {port} 已被占用")
                status_label.configure(text_color="#e74c3c")
                return None

            status_var.set(f"✅ 端口 {port} 可用")
            status_label.configure(text_color="#27ae60")
            return port
        except ValueError:
            status_var.set("❌ 请输入有效端口号")
            status_label.configure(text_color="#e74c3c")
            return None

    def on_port_change(*args):
        """端口变化时验证"""
        validate_and_check()

    port_var.trace_add("write", on_port_change)

    def on_start():
        """点击启动按钮"""
        port = validate_and_check()
        if port is None:
            return

        # 获取语言设置
        lang = lang_var.get().split(" - ")[0]

        # 保存配置
        if remember_var.get():
            save_config({
                "port": port,
                "remember_port": True,
                "auto_open_browser": browser_var.get(),
                "language": lang
            })

        result["port"] = port
        result["auto_open"] = browser_var.get()
        result["language"] = lang
        root.quit()
        root.destroy()

    def on_cancel():
        """点击取消按钮"""
        root.quit()
        root.destroy()

    # 按钮区域
    button_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
    button_frame.pack(fill="x", pady=(15, 0))

    start_btn = ctk.CTkButton(
        button_frame,
        text="启动 Start",
        command=on_start,
        width=160,
        height=42,
        corner_radius=8,
        font=ctk.CTkFont(size=15, weight="bold"),
        fg_color="#3b82f6",
        hover_color="#2563eb"
    )
    start_btn.pack(side="left", padx=(0, 12))

    cancel_btn = ctk.CTkButton(
        button_frame,
        text="取消 Cancel",
        command=on_cancel,
        width=100,
        height=42,
        corner_radius=8,
        font=ctk.CTkFont(size=14),
        fg_color="#f1f5f9",
        text_color="#64748b",
        hover_color="#e2e8f0"
    )
    cancel_btn.pack(side="left")

    # 绑定快捷键
    root.bind("<Return>", lambda e: on_start())
    root.bind("<Escape>", lambda e: on_cancel())

    # 初始验证
    validate_and_check()

    # 聚焦到端口输入框
    port_entry.focus_set()

    # 运行主循环
    root.mainloop()

    # 用户选择后启动服务器
    if result["port"]:
        port = result["port"]
        auto_open = result["auto_open"]

        # 自动打开浏览器
        if auto_open:
            def open_browser():
                import time
                time.sleep(1.5)  # 等待服务器启动
                webbrowser.open(f"http://localhost:{port}")
            threading.Thread(target=open_browser, daemon=True).start()

        # 加载选定的语言
        from kiro_gate.web.i18n import load_language
        load_language(result["language"])

        # 启动服务器
        from kiro_gate.main import run
        run(port)


def _launch_with_tkinter():
    """传统 tkinter 后备方案"""
    import tkinter as tk
    from tkinter import ttk

    config = load_config()

    root = tk.Tk()
    root.title("KiroGate")
    root.resizable(False, False)

    window_width = 400
    window_height = 320
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = (screen_width - window_width) // 2
    y = (screen_height - window_height) // 2
    root.geometry(f"{window_width}x{window_height}+{x}+{y}")

    style = ttk.Style()
    if sys.platform == "win32":
        style.theme_use("vista")

    main_frame = ttk.Frame(root, padding=20)
    main_frame.pack(fill="both", expand=True)

    title_label = ttk.Label(
        main_frame,
        text="⚡ KiroGate",
        font=("Segoe UI", 18, "bold") if sys.platform == "win32" else ("SF Pro", 18, "bold")
    )
    title_label.pack(pady=(0, 5))

    version_label = ttk.Label(main_frame, text="v2.12.51522", foreground="gray")
    version_label.pack(pady=(0, 20))

    port_frame = ttk.Frame(main_frame)
    port_frame.pack(fill="x", pady=10)

    port_label = ttk.Label(port_frame, text="端口 Port:")
    port_label.pack(side="left")

    port_var = tk.StringVar(value=str(config.get("port", 8080)))
    port_entry = ttk.Entry(port_frame, textvariable=port_var, width=10, justify="center")
    port_entry.pack(side="left", padx=10)

    port_hint = ttk.Label(port_frame, text="(1024-65535)", foreground="gray")
    port_hint.pack(side="left")

    status_var = tk.StringVar(value="")
    status_label = ttk.Label(main_frame, textvariable=status_var, foreground="gray")
    status_label.pack(pady=5)

    options_frame = ttk.Frame(main_frame)
    options_frame.pack(fill="x", pady=10)

    remember_var = tk.BooleanVar(value=config.get("remember_port", True))
    remember_check = ttk.Checkbutton(options_frame, text="记住端口 Remember port", variable=remember_var)
    remember_check.pack(anchor="w")

    browser_var = tk.BooleanVar(value=config.get("auto_open_browser", True))
    browser_check = ttk.Checkbutton(options_frame, text="自动打开浏览器 Auto open browser", variable=browser_var)
    browser_check.pack(anchor="w")

    lang_frame = ttk.Frame(main_frame)
    lang_frame.pack(fill="x", pady=5)

    lang_label = ttk.Label(lang_frame, text="语言 Language:")
    lang_label.pack(side="left")

    lang_var = tk.StringVar(value=config.get("language", "zh"))
    lang_combo = ttk.Combobox(lang_frame, textvariable=lang_var, state="readonly", width=15)
    lang_combo["values"] = ("zh - 中文", "en - English")
    lang_combo.set("zh - 中文" if lang_var.get() == "zh" else "en - English")
    lang_combo.pack(side="left", padx=10)

    button_frame = ttk.Frame(main_frame)
    button_frame.pack(pady=20)

    result = {"port": None, "auto_open": False, "language": "zh"}

    def validate_and_check():
        try:
            port = int(port_var.get())
            if port < 1024 or port > 65535:
                status_var.set("❌ 端口范围 1024-65535")
                status_label.configure(foreground="red")
                return None

            if not check_port_available(port):
                status_var.set(f"❌ 端口 {port} 已被占用")
                status_label.configure(foreground="red")
                return None

            status_var.set(f"✅ 端口 {port} 可用")
            status_label.configure(foreground="green")
            return port
        except ValueError:
            status_var.set("❌ 请输入有效端口号")
            status_label.configure(foreground="red")
            return None

    def on_port_change(*args):
        validate_and_check()

    port_var.trace_add("write", on_port_change)

    def on_start():
        port = validate_and_check()
        if port is None:
            return

        lang = lang_combo.get().split(" - ")[0]

        if remember_var.get():
            save_config({
                "port": port,
                "remember_port": True,
                "auto_open_browser": browser_var.get(),
                "language": lang
            })

        result["port"] = port
        result["auto_open"] = browser_var.get()
        result["language"] = lang
        root.quit()
        root.destroy()

    def on_cancel():
        root.quit()
        root.destroy()

    start_btn = ttk.Button(button_frame, text="▶ 启动 Start", command=on_start, width=18)
    start_btn.pack(side="left", padx=5)

    cancel_btn = ttk.Button(button_frame, text="取消 Cancel", command=on_cancel, width=12)
    cancel_btn.pack(side="left", padx=5)

    root.bind("<Return>", lambda e: on_start())
    root.bind("<Escape>", lambda e: on_cancel())

    validate_and_check()
    port_entry.focus_set()
    port_entry.select_range(0, tk.END)

    root.mainloop()

    if result["port"]:
        port = result["port"]
        auto_open = result["auto_open"]

        if auto_open:
            def open_browser():
                import time
                time.sleep(1.5)
                webbrowser.open(f"http://localhost:{port}")
            threading.Thread(target=open_browser, daemon=True).start()

        from kiro_gate.web.i18n import load_language
        load_language(result["language"])

        from kiro_gate.main import run
        run(port)


if __name__ == "__main__":
    launch_with_ui()
