"""
VoxCPM2 语音转换应用 - 配置文件
基于 VoxCPM2 模型的配置
"""
import os
from pathlib import Path

# 注意：环境变量的主要设置已在 app.py 最顶部进行
# 此处保留作为冗余保障（在某些导入顺序下可能不生效）
os.environ["TORCHDYNAMO_DISABLE"] = "1"
os.environ["TORCHINDUCTOR_AUTOGRAD_CACHE"] = "0"
os.environ["TORCHINDUCTOR_FX_GRAPH_CACHE"] = "0"


# ==================== 模型配置 ====================
MODEL_CONFIG = {
    "model_path": "./models/VoxCPM2",  # VoxCPM2 模型路径（相对路径）
    "device": "cuda",  # 运行设备：cuda 或 cpu
    "model_version": "VoxCPM2",
    "model_size": "2B",  # 20亿参数
}

# ==================== ASR 配置 ====================
ASR_CONFIG = {
    "model_size": "Systran/faster-whisper-base",  # 完整模型 ID
    "language": "zh",  # 默认语言: zh (中文), en (英文)
    "model_path": None,  # 默认使用自动下载（首次运行会缓存）
    "local_files_only": False,  # 首次运行设为 False，后续可设为 True
}

# ==================== 音频配置 ====================
AUDIO_CONFIG = {
    "sample_rate": 48000,  # VoxCPM2 统一输出 48kHz
    "max_duration": 60,  # 最大音频时长（秒）
    "min_duration": 1,  # 最小音频时长（秒）
    "max_file_size_mb": 50,  # 最大文件大小（MB）
    "supported_formats": [".wav", ".mp3", ".flac", ".m4a"],
}

# ==================== 目录配置 ====================
# 使用 pathlib 增强路径鲁棒性
BASE_DIR = Path(__file__).resolve().parent
UPLOAD_FOLDER = BASE_DIR / "uploads"
OUTPUT_FOLDER = BASE_DIR / "outputs"

# 确保目录存在
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

# ==================== API 配置 ====================
API_CONFIG = {
    "host": "0.0.0.0",
    "port": 7860,  # 魔搭社区标准端口
    "backup_port": 7861,  # 备用端口
    "debug": False,
}

# ==================== Gradio 配置 ====================
GRADIO_CONFIG = {
    "share": False,  # 魔搭社区不需要生成公网链接
    "show_error": True,
    "theme": "soft",
}
