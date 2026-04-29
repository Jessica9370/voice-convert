"""
VoxCPM2 声音设计服务 - 使用提示词引擎
"""
import os
from models.voxcpm2_model import get_voxcpm2_model
from services.prompt_engine import format_voice_design_prompt

def generate_voice_design(text: str, voice_description: str, language_hint: str = None) -> str:
    """
    声音设计模式 - 使用自然语言描述生成语音
    
    Args:
        text: 目标文本（中文）
        voice_description: 音色描述（中文，后台自动格式化）
        language_hint: 语言/方言引导（可选）
        
    Returns:
        生成的音频文件路径
    """
    if not text or not text.strip():
        raise ValueError("目标文本不能为空")
    
    if not voice_description or not voice_description.strip():
        raise ValueError("音色描述不能为空")
    
    # 获取模型实例
    model = get_voxcpm2_model()
    
    # 使用提示词引擎格式化
    formatted_prompt = format_voice_design_prompt(
        text=text.strip(),
        voice_description=voice_description.strip(),
        language_hint=language_hint
    )
    
    print(f"[Voice Design] 格式化后提示词: {formatted_prompt[:80]}...")
    
    # 调用模型生成
    output_path = model.generate_voice_design_direct(
        formatted_prompt=formatted_prompt
    )
    
    return output_path
