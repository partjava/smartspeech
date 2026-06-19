#!/usr/bin/env python3
"""
Smart Speech System - 智能语音识别与合成系统
"""

import sys
import os
import subprocess

# 确保项目根目录在 sys.path 中
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

if __name__ == "__main__":
    # 运行 Streamlit 应用
    app_path = os.path.join(PROJECT_ROOT, "src", "ui", "app.py")
    subprocess.run([
        sys.executable, "-m", "streamlit", "run", app_path,
        "--server.port", "8501",
        "--server.headless", "true"
    ])
