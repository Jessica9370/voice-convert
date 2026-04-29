"""
声音设计服务 - VoxCPM2
使用自然语言描述生成语音
"""
import os
from models.voxcpm2_model import get_voxcpm2_model


def generate_voice_design(text: str, voice_description: str) -> str:
    """
    声音设计模式 - 使用自然语言描述生成语音
    
    Args:
        text: 目标文本
        voice_description: 音色描述（例如："年轻女声，温柔语气，中等语速"）
        
    Returns:
        生成的音频文件路径
    """
    if not text or not text.strip():
        raise ValueError("目标文本不能为空")
    
    if not voice_description or not voice_description.strip():
        raise ValueError("音色描述不能为空")
    
    # 获取模型实例
    model = get_voxcpm2_model()
    
    # 调用模型生成
    output_path = model.generate_voice_design(
        text=text.strip(),
        voice_description=voice_description.strip()
    )
    
    return output_path
