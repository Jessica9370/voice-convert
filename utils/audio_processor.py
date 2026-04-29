"""
音频处理工具模块
"""
import os
import uuid
from pathlib import Path
from typing import Optional
import soundfile as sf
import numpy as np
from pydub import AudioSegment
import config


def validate_audio_file(file_path: str) -> dict:
    """
    验证音频文件
    
    Args:
        file_path: 音频文件路径
        
    Returns:
        包含验证结果的字典
    """
    result = {
        "valid": False,
        "error": None,
        "duration": None,
        "sample_rate": None,
    }
    
    try:
        # 检查文件是否存在
        if not os.path.exists(file_path):
            result["error"] = "文件不存在"
            return result
        
        # 检查文件大小
        file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
        if file_size_mb > config.AUDIO_CONFIG["max_file_size_mb"]:
            result["error"] = f"文件大小超过限制（最大 {config.AUDIO_CONFIG['max_file_size_mb']}MB）"
            return result
        
        # 检查文件格式
        file_ext = Path(file_path).suffix.lower()
        if file_ext not in config.AUDIO_CONFIG["supported_formats"]:
            result["error"] = f"不支持的文件格式：{file_ext}"
            return result
        
        # 读取音频信息
        # MP3、M4A、FLAC 使用 pydub（依赖 ffmpeg）
        # WAV 使用 soundfile（更快）
        if file_ext in [".mp3", ".m4a", ".flac"]:
            audio = AudioSegment.from_file(file_path, format=file_ext[1:])
            result["duration"] = len(audio) / 1000.0  # 转换为秒
            result["sample_rate"] = audio.frame_rate
        else:
            # WAV 格式
            data, samplerate = sf.read(file_path)
            result["duration"] = len(data) / samplerate
            result["sample_rate"] = samplerate
        
        result["valid"] = True
        
    except Exception as e:
        result["error"] = f"音频文件验证失败：{str(e)}"
    
    return result


def convert_audio_format(input_path: str, output_path: str = None, 
                         target_sr: int = None) -> str:
    """
    转换音频格式和采样率
    
    Args:
        input_path: 输入音频文件路径
        output_path: 输出音频文件路径（可选，默认自动生成）
        target_sr: 目标采样率（可选，默认使用配置值）
        
    Returns:
        输出音频文件路径
    """
    if output_path is None:
        output_path = os.path.join(
            config.OUTPUT_FOLDER,
            f"converted_{uuid.uuid4().hex}.wav"
        )
    
    if target_sr is None:
        target_sr = config.AUDIO_CONFIG["sample_rate"]
    
    try:
        # 读取音频
        file_ext = Path(input_path).suffix.lower()
        
        # MP3、M4A、FLAC 使用 pydub（依赖 ffmpeg）
        if file_ext in [".mp3", ".m4a", ".flac"]:
            audio = AudioSegment.from_file(input_path, format=file_ext[1:])
            audio = audio.set_frame_rate(target_sr)
            audio.export(output_path, format="wav")
        else:
            # WAV 格式使用 soundfile
            data, samplerate = sf.read(input_path)
            
            # 如果采样率不同，需要重采样
            if samplerate != target_sr:
                # 简单的线性插值重采样
                num_samples = int(len(data) * target_sr / samplerate)
                indices = np.linspace(0, len(data), num_samples, endpoint=False)
                
                if data.ndim == 1:
                    data = np.interp(indices, np.arange(len(data)), data)
                else:
                    # 多声道音频
                    resampled_data = np.zeros((num_samples, data.shape[1]))
                    for ch in range(data.shape[1]):
                        resampled_data[:, ch] = np.interp(
                            indices, np.arange(len(data)), data[:, ch]
                        )
                    data = resampled_data
            
            # 保存为 WAV 格式
            sf.write(output_path, data, target_sr)
        
        return output_path
        
    except Exception as e:
        raise Exception(f"音频格式转换失败：{str(e)}")


def get_audio_duration(file_path: str) -> float:
    """
    获取音频时长（秒）
    
    Args:
        file_path: 音频文件路径
        
    Returns:
        音频时长（秒）
    """
    try:
        file_ext = Path(file_path).suffix.lower()
        
        # MP3、M4A、FLAC 使用 pydub
        if file_ext in [".mp3", ".m4a", ".flac"]:
            audio = AudioSegment.from_file(file_path, format=file_ext[1:])
            return len(audio) / 1000.0
        else:
            # WAV 格式
            data, samplerate = sf.read(file_path)
            return len(data) / samplerate
    except Exception as e:
        raise Exception(f"获取音频时长失败：{str(e)}")


def save_uploaded_audio(uploaded_file, upload_dir: str = None) -> str:
    """
    保存上传的音频文件
    
    Args:
        uploaded_file: 上传的文件对象（Gradio 或 FastAPI）
        upload_dir: 上传目录（可选）
        
    Returns:
        保存后的文件路径
    """
    if upload_dir is None:
        upload_dir = config.UPLOAD_FOLDER
    
    # 生成唯一文件名
    filename = f"{uuid.uuid4().hex}{Path(uploaded_file.name).suffix}"
    output_path = os.path.join(upload_dir, filename)
    
    # 保存文件
    if hasattr(uploaded_file, 'save'):
        # Gradio 上传文件
        uploaded_file.save(output_path)
    else:
        # FastAPI UploadFile
        with open(output_path, "wb") as buffer:
            buffer.write(uploaded_file.file.read())
    
    return output_path
