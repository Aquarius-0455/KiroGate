# -*- mode: python ; coding: utf-8 -*-
# KiroGate PyInstaller spec file
# This provides complete control over module collection

import sys
from pathlib import Path

block_cipher = None

# Get the source directory
src_path = Path('.').resolve()

# Explicitly list all Python modules to include
all_modules = [
    'kiro_gate',
    'kiro_gate.main',
    'kiro_gate.config',
    'kiro_gate.converters',
    'kiro_gate.launcher',
    'kiro_gate.cli',
    'kiro_gate.web',
    'kiro_gate.web.webui',
    'kiro_gate.web.i18n',
    'kiro_gate.core',
    'kiro_gate.core.account',
    'kiro_gate.core.state',
    'kiro_gate.core.persistence',
    'kiro_gate.core.scheduler',
    'kiro_gate.core.stats',
    'kiro_gate.core.retry',
    'kiro_gate.core.browser',
    'kiro_gate.core.flow_monitor',
    'kiro_gate.core.usage',
    'kiro_gate.handlers',
    'kiro_gate.handlers.anthropic',
    'kiro_gate.handlers.openai',
    'kiro_gate.handlers.responses',
    'kiro_gate.handlers.gemini',
    'kiro_gate.handlers.admin',
    'kiro_gate.credential',
    'kiro_gate.credential.types',
    'kiro_gate.credential.fingerprint',
    'kiro_gate.credential.quota',
    'kiro_gate.credential.refresher',
    'kiro_gate.auth',
    'kiro_gate.auth.device_flow',
]

# Data files to include
datas = [
    ('assets', 'assets'),
    ('kiro_gate/docs', 'kiro_gate/docs'),
    ('kiro_gate/web/i18n', 'kiro_gate/web/i18n'),
    ('kiro_gate/web/webui.py', 'kiro_gate/web'),
]

# Hidden imports for dependencies
hiddenimports = [
    'uvicorn.logging',
    'uvicorn.protocols.http',
    'uvicorn.protocols.http.auto',
    'uvicorn.protocols.http.h11_impl',
    'uvicorn.protocols.websockets',
    'uvicorn.protocols.websockets.auto',
    'uvicorn.lifespan',
    'uvicorn.lifespan.on',
    'httpx',
    'httpx._transports',
    'httpx._transports.default',
    'anyio',
    'anyio._backends',
    'anyio._backends._asyncio',
] + all_modules

a = Analysis(
    ['run.py'],
    pathex=[str(src_path)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=['hooks'],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='KiroGate',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/icon.ico' if sys.platform == 'win32' else None,
)
