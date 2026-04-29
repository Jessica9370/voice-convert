"""
语音识别服务（ASR）- 使用 faster-whisper
"""
import os
from typing import Optional
from faster_whisper import WhisperModel
import config


class ASRService:
    """自动语音识别服务"""
    
    def __init__(self, model_size: str = None, device: str = "auto", model_path: str = None, local_files_only: bool = None):
        """
        初始化 ASR 服务
        
        Args:
            model_size: Whisper 模型大小（tiny, base, small, medium, large-v3）或完整模型 ID（如 Systran/faster-whisper-base）
            device: 运行设备（cpu, cuda, auto）
            model_path: 本地模型路径（可选，如果提供则从本地加载）
            local_files_only: 是否仅使用本地文件，禁用联网（默认从配置读取）
        """
        self.model_size = model_size or config.ASR_CONFIG["model_size"]
        self.device = device
        self.model_path = model_path or config.ASR_CONFIG.get("model_path")
        self.local_files_only = local_files_only if local_files_only is not None else config.ASR_CONFIG.get("local_files_only", False)
        
        print(f"正在加载 Whisper 模型: {self.model_size}...")
        if self.local_files_only:
            print("✅ 本地模式：禁用联网检查")
        if self.model_path:
            print(f"使用本地模型路径: {self.model_path}")
            
            # 检查路径是否存在
            if not os.path.exists(self.model_path):
                print(f"⚠️  警告：本地模型路径不存在: {self.model_path}")
                # 如果路径不存在，尝试使用 model_size 从缓存加载
                self.model_path = None
        
        try:
            # 如果提供了本地路径且存在，直接从本地加载（不使用 local_files_only）
            if self.model_path and os.path.exists(self.model_path):
                print(f"✅ 从本地路径加载模型: {self.model_path}")
                # 使用本地路径时不需要 local_files_only 参数
                self.model = WhisperModel(
                    self.model_path,
                    device=self.device,
                    compute_type="int8" if device == "cpu" else "float16"
                )
            else:
                # 从 HuggingFace Hub 或本地缓存加载（使用 local_files_only）
                if self.local_files_only:
                    print(f"⚠️  本地模式：仅从缓存加载模型 {self.model_size}，不联网")
                self.model = WhisperModel(
                    self.model_size,
                    device=self.device,
                    compute_type="int8" if device == "cpu" else "float16",
                    local_files_only=self.local_files_only
                )
            print("Whisper 模型加载成功！")
        except Exception as e:
            error_msg = str(e)
            print(f"Whisper 模型加载失败: {error_msg}")
            
            # 提供更友好的错误提示
            if "Hub" in error_msg or "internet connection" in error_msg.lower():
                raise Exception(
                    "ASR 模型加载失败：无法从 HuggingFace Hub 下载模型。\n"
                    "请检查网络连接，或使用以下解决方案：\n"
                    "1. 在 AutoDL 上运行: bash download_whisper_model.sh\n"
                    "2. 在极致克隆模式中关闭'自动识别'，手动输入参考文本\n"
                    f"详细错误: {error_msg}"
                )
            else:
                raise
    
    def transcribe(self, audio_path: str, language: str = None) -> str:
        """
        将音频文件转换为文本
        
        Args:
            audio_path: 音频文件路径
            language: 语言代码（可选，默认使用配置值）
            
        Returns:
            识别出的文本
        """
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"音频文件不存在: {audio_path}")
        
        try:
            print(f"正在识别音频: {audio_path}")
            
            segments, info = self.model.transcribe(
                audio_path,
                language=language or config.ASR_CONFIG["language"],
                beam_size=5,
                vad_filter=True  # 启用语音活动检测
            )
            
            # 拼接所有片段的文本
            transcribed_text = "".join([segment.text for segment in segments])
            
            print(f"识别完成，时长: {info.duration:.2f}秒, 语言: {info.language}")
            print(f"识别文本: {transcribed_text[:100]}..." if len(transcribed_text) > 100 else f"识别文本: {transcribed_text}")
            
            return transcribed_text.strip()
            
        except Exception as e:
            raise Exception(f"语音识别失败: {str(e)}")
    
    def transcribe_with_timestamps(self, audio_path: str, language: str = None) -> list:
        """
        将音频文件转换为带时间戳的文本
        
        Args:
            audio_path: 音频文件路径
            language: 语言代码（可选）
            
        Returns:
            包含文本和时间戳的列表
        """
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"音频文件不存在: {audio_path}")
        
        try:
            segments, info = self.model.transcribe(
                audio_path,
                language=language or config.ASR_CONFIG["language"],
                beam_size=5,
                vad_filter=True
            )
            
            result = []
            for segment in segments:
                result.append({
                    "text": segment.text,
                    "start": segment.start,
                    "end": segment.end,
                })
            
            return result
            
        except Exception as e:
            raise Exception(f"语音识别失败: {str(e)}")


# 全局 ASR 服务实例（延迟加载）
_asr_service_instance = None


def get_asr_service() -> ASRService:
    """
    获取 ASR 服务单例
    
    Returns:
        ASRService 实例
    """
    global _asr_service_instance
    if _asr_service_instance is None:
        # 从配置中读取模型路径和 local_files_only
        model_path = config.ASR_CONFIG.get("model_path")
        local_files_only = config.ASR_CONFIG.get("local_files_only", False)
        _asr_service_instance = ASRService(
            model_path=model_path,
            local_files_only=local_files_only
        )
    return _asr_service_instance


def transcribe_audio(audio_path: str, language: str = None) -> str:
    """
    便捷函数：识别音频文件
    
    Args:
        audio_path: 音频文件路径
        language: 语言代码（可选）
        
    Returns:
        识别出的文本
    """
    asr = get_asr_service()
    return asr.transcribe(audio_path, language)
