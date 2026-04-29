# ========== 必须在导入任何包之前设置，解决 PyTorch 2.12 的 bug ==========
import os
os.environ["TORCHDYNAMO_DISABLE"] = "1"
os.environ["TORCHINDUCTOR_AUTOGRAD_CACHE"] = "0"
os.environ["TORCHINDUCTOR_FX_GRAPH_CACHE"] = "0"
# ====================================================================

"""
VoxCPM2 语音转换应用 - 主启动文件
魔搭社区部署版本
"""
import sys

# 将项目根目录加入路径
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

import gradio as gr
from services.voice_design_v2 import generate_voice_design
from services.controllable_clone import generate_controllable_clone
from services.ultimate_clone import generate_ultimate_clone
from services.prompt_engine import get_language_options
import config


# ==================== 事件处理 ====================

def generate_voice_design_handler(text, voice_description, language_hint):
    """声音设计模式"""
    if not text or not text.strip():
        return None, None, "❌ 请输入目标文本"
    if not voice_description or not voice_description.strip():
        return None, None, "❌ 请输入音色描述"
    try:
        output_path = generate_voice_design(
            text=text,
            voice_description=voice_description,
            language_hint=language_hint
        )
        return output_path, output_path, "✅ 生成成功！"
    except Exception as e:
        return None, None, f"❌ 生成失败: {str(e)}"


def generate_controllable_clone_handler(text, audio, reference_text, style_prompt):
    """可控克隆模式"""
    print(f"\n{'='*60}")
    print(f"[DEBUG] generate_controllable_clone_handler called")
    print(f"{'='*60}\n")
    
    if not text or not text.strip():
        return None, None, "❌ 请输入目标文本"
    if audio is None:
        return None, None, "❌ 请上传参考音频"
    if not reference_text or not reference_text.strip():
        return None, None, "❌ 请输入参考音频文本"
    try:
        output_path = generate_controllable_clone(
            text=text, reference_audio_path=audio,
            reference_text=reference_text, style_prompt=style_prompt
        )
        return output_path, output_path, "✅ 生成成功！"
    except Exception as e:
        import traceback
        print(f"[ERROR] {traceback.format_exc()}")
        return None, None, f"❌ 生成失败: {str(e)}"


def generate_ultimate_clone_handler(text, audio, auto_transcribe, manual_text):
    """极致克隆模式"""
    print(f"\n{'='*60}")
    print(f"[DEBUG] generate_ultimate_clone_handler called")
    print(f"{'='*60}\n")
    
    if not text or not text.strip():
        return None, None, "❌ 请输入目标文本"
    if audio is None:
        return None, None, "❌ 请上传参考音频"
    if not auto_transcribe and (not manual_text or not manual_text.strip()):
        return None, None, "❌ 自动识别已关闭,请输入参考文本"
    try:
        output_path = generate_ultimate_clone(
            text=text, reference_audio_path=audio,
            auto_transcribe=auto_transcribe,
            manual_text=manual_text if not auto_transcribe else None
        )
        return output_path, output_path, "✅ 生成成功！"
    except Exception as e:
        import traceback
        print(f"[ERROR] {traceback.format_exc()}")
        return None, None, f"❌ 生成失败: {str(e)}"


# ==================== CSS 样式 ====================
custom_css = """
.gradio-container {
    background: linear-gradient(135deg, #f5f7fa 0%, #e8f0fe 100%) !important;
    max-width: 100% !important;
    padding: 20px !important;
    font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', Roboto, sans-serif !important;
}

h1 {
    color: #1a365d !important;
    font-weight: 700 !important;
    text-align: center !important;
    margin-bottom: 8px !important;
    font-size: 36px !important;
    letter-spacing: -0.5px !important;
    line-height: 1.2 !important;
}

.subtitle-main {
    text-align: center !important;
    color: #718096 !important;
    font-size: 15px !important;
    margin-top: -5px !important;
    margin-bottom: 20px !important;
}

.tab-nav {
    background: white !important;
    border-radius: 16px !important;
    box-shadow: 0 4px 20px rgba(0,0,0,0.08) !important;
    padding: 12px !important;
    margin-bottom: 24px !important;
}

.tab-nav button {
    border-radius: 12px !important;
    font-weight: 600 !important;
    padding: 14px 28px !important;
    font-size: 15px !important;
    transition: all 0.3s ease !important;
}

.tab-nav button.selected {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
    color: white !important;
    box-shadow: 0 4px 16px rgba(102, 126, 234, 0.3) !important;
}

.content-card {
    background: white !important;
    border-radius: 20px !important;
    padding: 35px !important;
    box-shadow: 0 4px 20px rgba(0,0,0,0.06) !important;
}

h3 {
    color: #1a365d !important;
    font-size: 24px !important;
    font-weight: 600 !important;
    margin: 0 0 8px 0 !important;
}

.subtitle {
    color: #718096 !important;
    font-size: 14px !important;
    margin: 0 0 25px 0 !important;
}

.wrap textarea, .wrap input[type="text"] {
    border-radius: 14px !important;
    border: 2px solid #e2e8f0 !important;
    background: #f7fafc !important;
    font-size: 15px !important;
    padding: 14px 18px !important;
}

.wrap textarea:focus, .wrap input[type="text"]:focus {
    border-color: #667eea !important;
    background: #ffffff !important;
    box-shadow: 0 0 0 4px rgba(102, 126, 234, 0.1) !important;
}

.primary {
    background: linear-gradient(135deg, #ff9a56 0%, #ff6b35 100%) !important;
    border: none !important;
    border-radius: 14px !important;
    font-weight: 600 !important;
    font-size: 16px !important;
    color: #ffffff !important;
    padding: 14px 32px !important;
    box-shadow: 0 4px 16px rgba(255, 107, 53, 0.3) !important;
    width: 100% !important;
}

.primary:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 24px rgba(255, 107, 53, 0.4) !important;
}

.status-box {
    background: #f7fafc !important;
    border-radius: 14px !important;
    border: 2px solid #e2e8f0 !important;
    min-height: 80px !important;
}

.audio-box {
    background: #f7fafc !important;
    border-radius: 14px !important;
    border: 2px solid #e2e8f0 !important;
    padding: 15px !important;
    min-height: 100px !important;
}

.form {
    background: #edf2f7 !important;
    border-radius: 12px !important;
    padding: 16px !important;
    border-left: 4px solid #667eea !important;
    margin-top: 20px !important;
}
"""

# ==================== 构建界面 ====================

with gr.Blocks(css=custom_css, title="VoxCPM2 语音转换") as demo:
    
    gr.Markdown("# 🎙️ VoxCPM2 语音转换平台")
    gr.Markdown("<div class='subtitle-main'>基于 2B 参数模型 | 30+语言 | 9种方言 | 48kHz高保真</div>")
    
    with gr.Tabs() as mode_tabs:
        
        # ========== 模式一：声音设计 ==========
        with gr.TabItem("🎨 声音设计"):
            gr.Markdown("### 💡 用自然语言描述生成全新音色")
            gr.Markdown("<p class='subtitle'>通过文字描述创造独一无二的音色</p>")
            
            with gr.Row():
                with gr.Column(scale=1):
                    gr.Markdown("**📥 输入配置**")
                    target_text_design = gr.Textbox(
                        label="📝 目标文本",
                        placeholder="输入需要合成的文本内容...",
                        lines=3
                    )
                    voice_description = gr.Textbox(
                        label="🎭 音色描述",
                        placeholder="例如：年轻女声，温柔语气，中等语速，带微笑",
                        lines=2
                    )
                    language_selector = gr.Dropdown(
                        choices=get_language_options(),
                        value="自动检测",
                        label="🌐 语言/方言引导（可选）"
                    )
                    btn_design = gr.Button("🎵 生成语音", variant="primary", size="lg")
                
                with gr.Column(scale=1):
                    gr.Markdown("**📤 生成结果**")
                    
                    # 示例放在右上空白处
                    gr.Examples(
                        examples=[
                            ["你好，欢迎使用语音转换系统！", "成熟男声，沉稳语气，缓慢语速", "自动检测"],
                            ["今天天气真好！", "活泼女声，开心语气，快速语速", "自动检测"],
                            ["请注意安全。", "严肃男声，认真语气，中等语速", "自动检测"],
                            ["今日新闻播报。", "专业播音员，清晰明亮，标准发音", "普通话"],
                            ["早晨饮茶先啦。", "中年女声，亲切温暖，粤语口音", "粤语"],
                        ],
                        inputs=[target_text_design, voice_description, language_selector],
                        label="💡 快速示例"
                    )
                    
                    # 音频播放器 - 卡片样式
                    output_audio_design = gr.Audio(
                        label=None,
                        type="filepath",
                        autoplay=False,
                        show_label=False,
                        elem_classes=["audio-box"]
                    )
                    
                    # 状态信息 - 卡片样式,显示中文label
                    status_design = gr.Textbox(
                        label="状态信息",
                        interactive=False,
                        lines=2,
                        elem_classes=["status-box"]
                    )
            
            gr.Info("💡 提示：使用英文音色描述效果更佳")
        
        # ========== 模式二：可控克隆 ==========
        with gr.TabItem("🎭 可控克隆"):
            gr.Markdown("### 🎤 上传参考音频克隆音色，可微调风格")
            gr.Markdown("<p class='subtitle'>上传3-10秒参考音频，克隆音色并调整风格</p>")
            
            with gr.Row():
                with gr.Column(scale=1):
                    gr.Markdown("**📥 输入配置**")
                    target_text_clone = gr.Textbox(
                        label="📝 目标文本",
                        placeholder="输入需要合成的文本内容...",
                        lines=3
                    )
                    audio_upload_clone = gr.Audio(
                        label="🎤 上传参考音频",
                        type="filepath",
                        sources=["upload"]
                    )
                    reference_text_clone = gr.Textbox(
                        label="📄 参考音频文本（必填）",
                        placeholder="请输入参考音频对应的准确文本...",
                        lines=2
                    )
                    style_prompt = gr.Textbox(
                        label="🎨 风格引导（可选）",
                        placeholder="例如：用更兴奋的语气和更快的语速说",
                        lines=2
                    )
                    btn_clone = gr.Button("🎵 生成语音", variant="primary", size="lg")
                
                with gr.Column(scale=1):
                    gr.Markdown("**📤 生成结果**")
                    
                    output_audio_clone = gr.Audio(
                        label=None,
                        type="filepath",
                        autoplay=False,
                        show_label=False,
                        elem_classes=["audio-box"]
                    )
                    
                    status_clone = gr.Textbox(
                        label="状态信息",
                        interactive=False,
                        lines=2,
                        elem_classes=["status-box"]
                    )
            
            gr.Info("💡 提示：参考音频建议 3-10 秒，清晰无噪音")
        
        # ========== 模式三：极致克隆 ==========
        with gr.TabItem("⚡ 极致克隆"):
            gr.Markdown("### ⭐ 高保真语音克隆，完整还原声音细节")
            gr.Markdown("<p class='subtitle'>自动识别参考文本，实现最高保真度克隆</p>")
            
            with gr.Row():
                with gr.Column(scale=1):
                    gr.Markdown("**📥 输入配置**")
                    target_text_ultimate = gr.Textbox(
                        label="📝 目标文本",
                        placeholder="输入需要合成的文本内容...",
                        lines=3
                    )
                    audio_upload_ultimate = gr.Audio(
                        label="🎤 上传参考音频",
                        type="filepath",
                        sources=["upload"]
                    )
                    auto_transcribe_toggle = gr.Checkbox(
                        label="✨ 自动识别参考文本（需联网）",
                        value=False
                    )
                    transcribe_text_manual = gr.Textbox(
                        label="📄 参考文本（手动输入）",
                        placeholder="请输入参考音频对应的准确文本...",
                        lines=2,
                        visible=True
                    )
                    btn_ultimate = gr.Button("🎵 生成语音", variant="primary", size="lg")
                
                with gr.Column(scale=1):
                    gr.Markdown("**📤 生成结果**")
                    
                    output_audio_ultimate = gr.Audio(
                        label=None,
                        type="filepath",
                        autoplay=False,
                        show_label=False,
                        elem_classes=["audio-box"]
                    )
                    
                    status_ultimate = gr.Textbox(
                        label="状态信息",
                        interactive=False,
                        lines=2,
                        elem_classes=["status-box"]
                    )
            
            gr.Info("💡 提示：开启自动识别后，系统将自动转录参考音频")
    
    # 绑定ASR开关事件
    auto_transcribe_toggle.change(
        fn=lambda auto: gr.update(visible=not auto),
        inputs=[auto_transcribe_toggle],
        outputs=[transcribe_text_manual]
    )
    
    # 绑定生成事件 - 返回3个值: 音频路径(2次,用于不同组件), 状态文本
    btn_design.click(
        fn=generate_voice_design_handler,
        inputs=[target_text_design, voice_description, language_selector],
        outputs=[output_audio_design, output_audio_design, status_design]
    )
    
    btn_clone.click(
        fn=generate_controllable_clone_handler,
        inputs=[target_text_clone, audio_upload_clone, reference_text_clone, style_prompt],
        outputs=[output_audio_clone, output_audio_clone, status_clone]
    )
    
    btn_ultimate.click(
        fn=generate_ultimate_clone_handler,
        inputs=[target_text_ultimate, audio_upload_ultimate, auto_transcribe_toggle, transcribe_text_manual],
        outputs=[output_audio_ultimate, output_audio_ultimate, status_ultimate]
    )


# ==================== 启动 ====================
if __name__ == "__main__":
    port = config.API_CONFIG["port"]
    print(f"\n{'='*60}")
    print(f"VoxCPM2 语音转换平台 - 魔搭社区版本")
    print(f"{'='*60}")
    print(f"端口: {port}")
    print(f"{'='*60}\n")
    
    demo.launch(
        server_name=config.API_CONFIG["host"],
        server_port=port,
        share=config.GRADIO_CONFIG["share"],
        show_error=config.GRADIO_CONFIG["show_error"]
    )
