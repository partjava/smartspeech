import os
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).resolve().parent.parent

import torch

# 模型配置
WHISPER_MODEL_SIZE = "medium"
# 自动检测 GPU
WHISPER_DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Using device: {WHISPER_DEVICE}")

# 临时文件目录
TEMP_DIR = BASE_DIR / "temp"
TEMP_DIR.mkdir(exist_ok=True)

# 默认 TTS 语音
DEFAULT_VOICE = "zh-CN-YunxiNeural"  # 微软云希（男声）
