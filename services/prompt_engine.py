"""
VoxCPM2 提示词引擎 - 统一格式与语言引导
"""
import re
from typing import Optional

# 支持的语言与方言配置
LANGUAGE_CONFIG = {
    "languages": [
        "普通话", "英语", "日语", "韩语", "法语", "德语", "西班牙语", 
        "俄语", "阿拉伯语", "意大利语", "葡萄牙语", "泰语", "越南语", 
        "印尼语", "马来语", "土耳其语", "荷兰语", "波兰语", "瑞典语", 
        "挪威语", "丹麦语", "芬兰语", "希腊语", "希伯来语", "印地语"
    ],
    "dialects": [
        "粤语", "四川话", "吴语", "东北话", "河南话", "陕西话", 
        "山东话", "天津话", "闽南话"
    ]
}

def clean_text(text: str) -> str:
    """清理文本：去除首尾空白，标准化标点"""
    if not text:
        return ""
    # 去除首尾空白
    text = text.strip()
    # 标准化中文标点到英文括号（模型对英文括号解析更稳定）
    text = text.replace("（", "(").replace("）", ")")
    # 去除多余空格
    text = re.sub(r'\s+', ' ', text)
    return text

def format_voice_design_prompt(
    text: str, 
    voice_description: str, 
    language_hint: Optional[str] = None
) -> str:
    """
    格式化声音设计提示词
    格式: (音色描述)目标文本
    自动处理标点、空格，并可选添加语言引导
    """
    text = clean_text(text)
    desc = clean_text(voice_description)
    
    if not text or not desc:
        raise ValueError("文本和音色描述不能为空")
    
    # 基础格式
    prompt = f"({desc}){text}"
    
    # 如果指定了语言/方言，添加上下文引导（放在括号内描述之后）
    if language_hint and language_hint != "自动检测":
        prompt = f"({desc}，使用{language_hint}发音){text}"
    
    return prompt

def get_language_options() -> list:
    """获取所有语言和方言选项"""
    return ["自动检测"] + LANGUAGE_CONFIG["dialects"] + LANGUAGE_CONFIG["languages"]
