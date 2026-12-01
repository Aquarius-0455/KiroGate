"""设备指纹生成"""
import hashlib
import os
import platform
import subprocess
import time
from pathlib import Path
from typing import Optional


def get_raw_machine_id() -> Optional[str]:
    """获取系统原始 Machine ID"""
    system = platform.system()
    
    try:
        if system == "Darwin":
            result = subprocess.run(
                ["ioreg", "-rd1", "-c", "IOPlatformExpertDevice"],
                capture_output=True, text=True, timeout=5
            )
            for line in result.stdout.split("\n"):
                if "IOPlatformUUID" in line:
                    return line.split("=")[1].strip().strip('"').lower()
        
        elif system == "Linux":
            for path in ["/etc/machine-id", "/var/lib/dbus/machine-id"]:
                if Path(path).exists():
                    return Path(path).read_text().strip().lower()
        
        elif system == "Windows":
            result = subprocess.run(
                ["wmic", "csproduct", "get", "UUID"],
                capture_output=True, text=True, timeout=5,
                creationflags=0x08000000
            )
            lines = [l.strip() for l in result.stdout.split("\n") if l.strip()]
            if len(lines) > 1:
                return lines[1].lower()
    except Exception:
        pass
    
    return None


def generate_machine_id(
    profile_arn: Optional[str] = None, 
    client_id: Optional[str] = None
) -> str:
    """生成基于凭证的唯一 Machine ID
    
    每个凭证生成独立的 Machine ID，避免多账号共用同一指纹被检测。
    优先级：profileArn > clientId > 系统硬件 ID
    添加时间因子：按小时变化，避免指纹完全固化。
    """
    unique_key = None
    if profile_arn:
        unique_key = profile_arn
    elif client_id:
        unique_key = client_id
    else:
        unique_key = get_raw_machine_id() or "KIRO_DEFAULT_MACHINE"
    
    hour_slot = int(time.time()) // 3600
    
    hasher = hashlib.sha256()
    hasher.update(unique_key.encode())
    hasher.update(hour_slot.to_bytes(8, 'little'))
    
    return hasher.hexdigest()


def get_kiro_version() -> str:
    """获取 Kiro IDE 版本号，服务器可通过环境变量显式指定"""
    configured_version = os.environ.get("KIRO_VERSION", "").strip()
    if configured_version:
        return configured_version

    system = platform.system()
    if system == "Darwin":
        kiro_paths = [
            "/Applications/Kiro.app/Contents/Info.plist",
            str(Path.home() / "Applications/Kiro.app/Contents/Info.plist"),
        ]
        for plist_path in kiro_paths:
            try:
                result = subprocess.run(
                    ["defaults", "read", plist_path, "CFBundleShortVersionString"],
                    capture_output=True, text=True, timeout=5
                )
                version = result.stdout.strip()
                if version:
                    return version
            except Exception:
                pass

    elif system == "Windows":
        import winreg

        uninstall_path = r"Software\Microsoft\Windows\CurrentVersion\Uninstall"
        for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
            try:
                with winreg.OpenKey(hive, uninstall_path) as uninstall_key:
                    for index in range(winreg.QueryInfoKey(uninstall_key)[0]):
                        try:
                            with winreg.OpenKey(uninstall_key, winreg.EnumKey(uninstall_key, index)) as app_key:
                                name = winreg.QueryValueEx(app_key, "DisplayName")[0]
                                if name == "Kiro" or name.startswith("Kiro ("):
                                    version = winreg.QueryValueEx(app_key, "DisplayVersion")[0].strip()
                                    if version:
                                        return version
                        except OSError:
                            continue
            except OSError:
                continue

    return "0.1.25"


def get_system_info() -> tuple:
    """获取系统运行时信息 (os_name, node_version)"""
    system = platform.system()
    
    if system == "Darwin":
        try:
            result = subprocess.run(
                ["sw_vers", "-productVersion"], 
                capture_output=True, text=True, timeout=5
            )
            version = result.stdout.strip() or "14.0"
            os_name = f"macos#{version}"
        except Exception:
            os_name = "macos#14.0"
    elif system == "Linux":
        try:
            result = subprocess.run(
                ["uname", "-r"], 
                capture_output=True, text=True, timeout=5
            )
            version = result.stdout.strip() or "5.15.0"
            os_name = f"linux#{version}"
        except Exception:
            os_name = "linux#5.15.0"
    elif system == "Windows":
        os_name = "windows#10.0"
    else:
        os_name = "other#1.0"
    
    node_version = "20.18.0"
    return os_name, node_version
