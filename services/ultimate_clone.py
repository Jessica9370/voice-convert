"""
极致克隆服务 - VoxCPM2
高保真音频延续式克隆
"""
import os
from utils.audio_processor import validate_audio_file, convert_audio_format
from services.asr_service import get_asr_service
from models.voxcpm2_model import get_voxcpm2_model


def generate_ultimate_clone(text: str, reference_audio_path: str,
                           auto_transcribe: bool = True,
                           manual_text: str = None) -> str:
    """
    极致克隆模式 - 基于参考音频和其文本进行高保真克隆
    
    Args:
        text: 目标文本
        reference_audio_path: 参考音频路径
        auto_transcribe: 是否自动识别参考音频文本
        manual_text: 手动输入的参考音频文本（当 auto_transcribe=False 时使用）
        
    Returns:
        生成的音频文件路径
    """
    if not text or not text.strip():
        raise ValueError("目标文本不能为空")
    
    if not reference_audio_path or not os.path.exists(reference_audio_path):
        raise FileNotFoundError(f"参考音频文件不存在: {reference_audio_path}")
    
    # 验证音频文件
    validation = validate_audio_file(reference_audio_path)
    if not validation["valid"]:
        raise ValueError(f"音频文件验证失败: {validation['error']}")
    
    # 转换音频格式为标准格式
    converted_audio_path = convert_audio_format(reference_audio_path)
    
    # 获取参考音频的文本
    transcribe_text = None
    
    if auto_transcribe:
        # 自动识别参考音频文本
        print("正在自动识别参考音频文本...")
        try:
            asr_service = get_asr_service()
            transcribe_text = asr_service.transcribe(converted_audio_path)
            print(f"识别结果: {transcribe_text[:100]}..." if len(transcribe_text) > 100 else f"识别结果: {transcribe_text}")
        except Exception as e:
            error_msg = str(e)
            print(f"ASR 识别失败: {error_msg}")
            raise ValueError(f"语音识别失败: {error_msg}\n\n建议：关闭'自动识别'选项，手动输入参考音频文本")
    else:
        # 使用手动输入的文本
        if not manual_text or not manual_text.strip():
            raise ValueError("自动识别已关闭，请提供手动输入的参考文本")
        transcribe_text = manual_text.strip()
    
    # 获取模型实例
    model = get_voxcpm2_model()
    
    # 调用模型生成
    output_path = model.generate_ultimate_clone(
        text=text.strip(),
        reference_audio_path=converted_audio_path,
        transcribe_text=transcribe_text
    )
    
    return output_path
