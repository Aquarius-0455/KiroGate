#!/usr/bin/env python3
"""KiroGate API Gateway 启动脚本"""
import sys

# ============================================================
# PyInstaller 显式导入块
# 这些导入确保 PyInstaller 能够检测到所有必要的模块
# 不要删除这些导入，即使 IDE 显示它们未被使用
# ============================================================
import kiro_gate
import kiro_gate.main
import kiro_gate.launcher
import kiro_gate.cli
import kiro_gate.config
import kiro_gate.converters
import kiro_gate.web
try:
    import kiro_gate.web.webui
except Exception:
    pass
import kiro_gate.web.i18n
import kiro_gate.core
import kiro_gate.core.account
import kiro_gate.core.state
import kiro_gate.core.persistence
import kiro_gate.core.scheduler
import kiro_gate.core.stats
import kiro_gate.core.retry
import kiro_gate.core.browser
import kiro_gate.core.flow_monitor
import kiro_gate.core.usage
import kiro_gate.handlers
import kiro_gate.handlers.anthropic
import kiro_gate.handlers.openai
import kiro_gate.handlers.responses
import kiro_gate.handlers.gemini
import kiro_gate.handlers.admin
import kiro_gate.credential
import kiro_gate.credential.types
import kiro_gate.credential.fingerprint
import kiro_gate.credential.quota
import kiro_gate.credential.refresher
import kiro_gate.auth
import kiro_gate.auth.device_flow
# ============================================================

if __name__ == "__main__":
    # CLI 子命令模式
    if len(sys.argv) > 1 and sys.argv[1] in ("accounts", "login", "status", "serve"):
        from kiro_gate.cli import main
        main()
    
    # --no-ui 模式：跳过 UI 直接启动
    elif len(sys.argv) > 1 and sys.argv[1] == "--no-ui":
        port = int(sys.argv[2]) if len(sys.argv) > 2 else 8080
        from kiro_gate.main import run
        run(port)
    
    # 兼容旧的启动方式: python run.py [port] (数字参数)
    elif len(sys.argv) > 1 and sys.argv[1].isdigit():
        port = int(sys.argv[1])
        from kiro_gate.main import run
        run(port)
    
    # 默认：显示端口配置 UI
    else:
        from kiro_gate.launcher import launch_with_ui
        launch_with_ui()
