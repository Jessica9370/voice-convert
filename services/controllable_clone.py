"""
可控克隆服务 - VoxCPM2
基于参考音频和风格引导生成语音
"""
import os
from utils.audio_processor import validate_audio_file, convert_audio_format
from models.voxcpm2_model import get_voxcpm2_model


def generate_controllable_clone(text: str, reference_audio_path: str,
                                reference_text: str,
                                style_prompt: str = None) -> str:
    """
    可控克隆模式 - 基于参考音频和风格引导生成语音
    
    Args:
        text: 目标文本
        reference_audio_path: 参考音频路径
        reference_text: 参考音频的文本（手动输入）
        style_prompt: 风格引导指令（可选）
        
    Returns:
        生成的音频文件路径
    """
    if not text or not text.strip():
        raise ValueError("目标文本不能为空")
    
    if not reference_audio_path or not os.path.exists(reference_audio_path):
        raise FileNotFoundError(f"参考音频文件不存在: {reference_audio_path}")
    
    if not reference_text or not reference_text.strip():
        raise ValueError("请提供参考音频对应的文本内容")
    
    # 验证音频文件
    validation = validate_audio_file(reference_audio_path)
    if not validation["valid"]:
        raise ValueError(f"音频文件验证失败: {validation['error']}")
    
    # 转换音频格式为标准格式
    converted_audio_path = convert_audio_format(reference_audio_path)
    
    # 获取模型实例
    model = get_voxcpm2_model()
    
    # 调用模型生成
    output_path = model.generate_controllable_clone(
        text=text.strip(),
        reference_audio_path=converted_audio_path,
        reference_text=reference_text.strip(),
        style_prompt=style_prompt.strip() if style_prompt else None
    )
    
    return output_path
