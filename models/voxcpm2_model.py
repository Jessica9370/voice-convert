"""
VoxCPM2 模型封装模块
基于 VoxCPM2 官方 API 的封装
"""
import os
import uuid
import torch
import soundfile as sf
from typing import Optional
from pathlib import Path
import config


class VoxCPM2Wrapper:
    """VoxCPM2 模型包装器"""
    
    def __init__(self, model_path: str = None, device: str = None):
        """
        初始化 VoxCPM2 模型
        
        Args:
            model_path: 模型路径
            device: 运行设备（cuda 或 cpu）
        """
        self.model_path = model_path or config.MODEL_CONFIG["model_path"]
        self.device = device or config.MODEL_CONFIG["device"]
        
        # 检查 CUDA 可用性
        if self.device == "cuda" and not torch.cuda.is_available():
            print("警告: CUDA 不可用，切换到 CPU 模式")
            self.device = "cpu"
        
        print(f"正在加载 VoxCPM2 模型 from: {self.model_path}")
        print(f"使用设备: {self.device}")
        
        try:
            self.model = self._load_model()
            self.model_loaded = True
            print("VoxCPM2 模型加载成功！")
        except Exception as e:
            print(f"VoxCPM2 模型加载失败: {e}")
            print("提示: 请确保已正确下载模型文件并放置在指定目录")
            self.model_loaded = False
            raise
    
    def _load_model(self):
        """
        加载 VoxCPM2 模型
        """
        # 保存原始的 torch.compile 函数
        _original_compile = None
        
        try:
            import torch
            
            # 保存原始函数
            _original_compile = torch.compile
            
            # 临时替换 torch.compile 为空操作
            # 避免 PyTorch 2.12 dev 版本的 bug: AssertionError: duplicate template name
            # voxcpm 内部使用了 torch.compile，我们需要将其替换为 no-op
            torch.compile = lambda model, *args, **kwargs: model
            
            from voxcpm import VoxCPM
            
            print("正在加载 VoxCPM2 模型...")
            print(f"模型路径: {self.model_path}")
            
            # 检查模型路径是否存在
            if not os.path.exists(self.model_path):
                raise FileNotFoundError(f"模型路径不存在: {self.model_path}")
            
            print("✅ 模型路径存在")
            
            # 检查关键文件
            required_files = ["model.safetensors", "config.json", "tokenizer.json"]
            missing_files = []
            for file in required_files:
                file_path = os.path.join(self.model_path, file)
                if not os.path.exists(file_path):
                    missing_files.append(file)
            
            if missing_files:
                print(f"⚠️  警告: 模型文件不完整，缺少: {', '.join(missing_files)}")
                raise FileNotFoundError(f"模型文件不完整，缺少: {', '.join(missing_files)}\n请确保下载了完整的 VoxCPM2 模型")
            else:
                print("✅ 模型文件完整")
            
            print("正在加载模型到内存...")
            print("(这可能需要 5-10 分钟，请耐心等待)")
            
            # 禁用 TorchDynamo 和 TorchInductor 以避免 PyTorch 2.12 dev 版本的 bug
            # 错误: AssertionError: duplicate template name
            torch._dynamo.config.disable = True
            os.environ["TORCHDYNAMO_DISABLE"] = "1"
            
            # 使用本地路径加载模型
            model = VoxCPM.from_pretrained(
                self.model_path,
                local_files_only=True  # 仅使用本地文件
            )
            
            print("✅ VoxCPM2 模型加载成功！")
            return model
            
        except ImportError:
            raise ImportError(
                "未找到 voxcpm 库，请运行: pip install voxcpm>=2.0.0\n"
                "确保 Python >= 3.10, PyTorch >= 2.5.0"
            )
        except FileNotFoundError:
            # 文件不存在的错误直接抛出，不需要恢复 torch.compile
            raise
        except Exception as e:
            error_msg = str(e)
            print(f"\n❌ VoxCPM2 模型加载失败: {error_msg}")
            raise Exception(f"VoxCPM2 模型加载失败: {error_msg}")
        finally:
            # 无论成功与否，都恢复原始的 torch.compile 函数
            # 这确保不会影响应用内其他地方的 torch.compile 调用
            if _original_compile is not None:
                try:
                    import torch
                    torch.compile = _original_compile
                    print("✅ 已恢复 torch.compile 原始函数")
                except Exception as e:
                    print(f"⚠️  警告: 恢复 torch.compile 失败: {e}")
    
    def generate_voice_design(self, text: str, voice_description: str, 
                              output_path: str = None) -> str:
        """
        模式一：声音设计 - 使用自然语言描述生成语音
        
        Args:
            text: 目标文本
            voice_description: 音色描述（例如："年轻女声，温柔语气，中等语速"）
            output_path: 输出音频路径（可选）
            
        Returns:
            生成的音频文件路径
        """
        if not self.model_loaded:
            raise RuntimeError("模型未加载")
        
        if output_path is None:
            output_path = os.path.join(
                config.OUTPUT_FOLDER,
                f"voice_design_{uuid.uuid4().hex}.wav"
            )
        
        try:
            print(f"【声音设计模式】生成语音...")
            print(f"  原始文本: {text}")
            print(f"  音色描述: {voice_description}")
            
            # VoxCPM2 Voice Design 模式
            # 格式: (音色描述)目标文本
            # 注意: 使用英文描述效果更佳，如: "A young woman, gentle and sweet voice"
            # 中文描述也可，但效果可能不如英文稳定
            combined_text = f"({voice_description.strip()}){text.strip()}"
            print(f"  组合文本: {combined_text}")
            print(f"  提示: 使用英文音色描述效果更佳")
            
            wav = self.model.generate(
                text=combined_text,
                cfg_value=2.0,
                inference_timesteps=10
            )
            
            # 获取模型的实际采样率并保存音频
            sample_rate = self.model.tts_model.sample_rate
            sf.write(output_path, wav, sample_rate)
            
            print(f"✅ 语音生成成功: {output_path}")
            return output_path
            
        except Exception as e:
            raise Exception(f"声音设计模式生成失败: {str(e)}")
    
    def generate_voice_design_direct(self, formatted_prompt: str,
                                     output_path: str = None) -> str:
        """
        模式一：声音设计 - 直接使用格式化后的提示词生成语音
        由提示词引擎处理格式，模型层只负责生成
        
        Args:
            formatted_prompt: 已格式化的完整提示词，如 "(年轻女声，温柔语气)你好"
            output_path: 输出音频路径（可选）
            
        Returns:
            生成的音频文件路径
        """
        if not self.model_loaded:
            raise RuntimeError("模型未加载")
        
        if not formatted_prompt or not formatted_prompt.strip():
            raise ValueError("提示词不能为空")
        
        if output_path is None:
            output_path = os.path.join(
                config.OUTPUT_FOLDER,
                f"voice_design_{uuid.uuid4().hex}.wav"
            )
        
        try:
            print(f"【声音设计模式-直接】生成语音...")
            print(f"  提示词: {formatted_prompt}")
            
            wav = self.model.generate(
                text=formatted_prompt.strip(),
                cfg_value=2.0,
                inference_timesteps=10
            )
            
            # 获取模型的实际采样率并保存音频
            sample_rate = self.model.tts_model.sample_rate
            sf.write(output_path, wav, sample_rate)
            
            print(f"✅ 语音生成成功: {output_path}")
            return output_path
            
        except Exception as e:
            raise Exception(f"声音设计模式生成失败: {str(e)}")
    
    def generate_controllable_clone(self, text: str, reference_audio_path: str,
                                    reference_text: str,
                                    style_prompt: str = None,
                                    output_path: str = None) -> str:
        """
        模式二：可控克隆 - 基于参考音频和风格引导生成语音
        
        Args:
            text: 目标文本
            reference_audio_path: 参考音频路径
            reference_text: 参考音频的文本
            style_prompt: 风格引导指令（可选）
            output_path: 输出音频路径（可选）
            
        Returns:
            生成的音频文件路径
        """
        if not self.model_loaded:
            raise RuntimeError("模型未加载")
        
        if not os.path.exists(reference_audio_path):
            raise FileNotFoundError(f"参考音频文件不存在: {reference_audio_path}")
        
        if not reference_text or not reference_text.strip():
            raise ValueError("请提供参考音频对应的文本内容")
        
        if output_path is None:
            output_path = os.path.join(
                config.OUTPUT_FOLDER,
                f"controllable_clone_{uuid.uuid4().hex}.wav"
            )
        
        try:
            print(f"【可控克隆模式】生成语音...")
            print(f"文本: {text[:50]}..." if len(text) > 50 else f"文本: {text}")
            print(f"参考音频: {reference_audio_path}")
            print(f"参考文本: {reference_text[:50]}..." if len(reference_text) > 50 else f"参考文本: {reference_text}")
            if style_prompt:
                print(f"风格引导: {style_prompt}（注：当前版本仅使用参考音频控制风格）")
            
            # VoxCPM2 Controllable Clone 模式
            # 注意：克隆模式不使用括号格式，只传递目标文本
            # 风格由参考音频的音色 + prompt_wav_path/prompt_text 参数控制
            wav = self.model.generate(
                text=text.strip(),
                prompt_wav_path=reference_audio_path,
                prompt_text=reference_text.strip(),
                cfg_value=2.0,
                inference_timesteps=10
            )
            
            # 获取模型的实际采样率并保存音频
            sample_rate = self.model.tts_model.sample_rate
            sf.write(output_path, wav, sample_rate)
            
            print(f"✅ 语音生成成功: {output_path}")
            return output_path
            
        except Exception as e:
            raise Exception(f"可控克隆模式生成失败: {str(e)}")
    
    def generate_ultimate_clone(self, text: str, reference_audio_path: str,
                                transcribe_text: str,
                                output_path: str = None) -> str:
        """
        模式三：极致克隆 - 高保真音频延续式克隆
        
        Args:
            text: 目标文本
            reference_audio_path: 参考音频路径
            transcribe_text: 参考音频的转录文本
            output_path: 输出音频路径（可选）
            
        Returns:
            生成的音频文件路径
        """
        if not self.model_loaded:
            raise RuntimeError("模型未加载")
        
        if not os.path.exists(reference_audio_path):
            raise FileNotFoundError(f"参考音频文件不存在: {reference_audio_path}")
        
        if not transcribe_text or not transcribe_text.strip():
            raise ValueError("请提供参考音频的转录文本")
        
        if output_path is None:
            output_path = os.path.join(
                config.OUTPUT_FOLDER,
                f"ultimate_clone_{uuid.uuid4().hex}.wav"
            )
        
        try:
            print(f"【极致克隆模式】生成语音...")
            print(f"文本: {text[:50]}..." if len(text) > 50 else f"文本: {text}")
            print(f"参考音频: {reference_audio_path}")
            print(f"参考文本: {transcribe_text[:50]}..." if len(transcribe_text) > 50 else f"参考文本: {transcribe_text}")
            
            # VoxCPM2 Ultimate Clone 模式
            wav = self.model.generate(
                text=text,
                prompt_wav_path=reference_audio_path,
                prompt_text=transcribe_text.strip(),
                cfg_value=2.0,
                inference_timesteps=10
            )
            
            # 获取模型的实际采样率并保存音频
            sample_rate = self.model.tts_model.sample_rate
            sf.write(output_path, wav, sample_rate)
            
            print(f"✅ 语音生成成功: {output_path}")
            return output_path
            
        except Exception as e:
            raise Exception(f"极致克隆模式生成失败: {str(e)}")
    
    def unload(self):
        """卸载模型，释放显存"""
        if hasattr(self, 'model') and self.model is not None:
            del self.model
            if self.device == "cuda":
                torch.cuda.empty_cache()
            print("模型已卸载")


# 全局模型实例（延迟加载）
_model_instance = None
_model_load_failed = False
_model_load_error = None


def get_voxcpm2_model() -> VoxCPM2Wrapper:
    """
    获取 VoxCPM2 模型单例
    
    Returns:
        VoxCPM2Wrapper 实例
        
    Raises:
        RuntimeError: 如果模型加载失败，提供详细的错误信息和解决建议
    """
    global _model_instance, _model_load_failed, _model_load_error
    
    # 如果之前加载失败，直接抛出缓存的错误信息
    if _model_load_failed:
        raise RuntimeError(
            f"模型加载失败：{_model_load_error}\n\n"
            "请检查：\n"
            "1. 模型文件是否已正确下载到 ./models/VoxCPM2/ 目录\n"
            "2. 模型文件是否完整（需包含 model.safetensors, config.json, tokenizer.json）\n"
            "3. 显存是否充足（建议 >= 12GB）\n"
            "4. 是否已安装 voxcpm 库（pip install voxcpm>=2.0.0）"
        )
    
    if _model_instance is None:
        try:
            _model_instance = VoxCPM2Wrapper()
        except Exception as e:
            _model_load_failed = True
            _model_load_error = str(e)
            # 抛出更友好的错误信息
            raise RuntimeError(
                f"模型加载失败：{str(e)}\n\n"
                "请检查：\n"
                "1. 模型文件是否已正确下载到 ./models/VoxCPM2/ 目录\n"
                "2. 模型文件是否完整（需包含 model.safetensors, config.json, tokenizer.json）\n"
                "3. 显存是否充足（建议 >= 12GB）\n"
                "4. 是否已安装 voxcpm 库（pip install voxcpm>=2.0.0）"
            )
    
    return _model_instance
