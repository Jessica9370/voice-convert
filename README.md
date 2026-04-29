# 🎙️ VoxCPM2 语音转换平台

基于 VoxCPM2 2B 参数模型的多模式语音合成系统，支持声音设计、可控克隆和极致克隆三种模式。

## ✨ 功能特性

### 三大核心模式

#### 🎨 模式一：声音设计
- 通过自然语言描述生成全新音色
- 支持 30+ 种语言和 9 种中文方言
- 无需参考音频，完全通过文字创造音色

#### 🎭 模式二：可控克隆
- 上传 3-10 秒参考音频克隆音色
- 可选风格引导（语速、语气、情感等）
- 需要手动输入参考音频文本

#### ⚡ 模式三：极致克隆
- 高保真语音克隆，完整还原声音细节
- 支持自动识别参考文本（基于 Whisper）
- 最高保真度的克隆效果

### 技术特性
- 🌐 **多语言支持**：普通话、英语、日语、韩语、法语等 30+ 语言
- 🗣️ **方言支持**：粤语、四川话、吴语、东北话等 9 种中文方言
- 🎵 **高保真合成**：48kHz 采样率，CD 级音质
- 📁 **格式兼容**：支持 WAV、MP3、FLAC、M4A 多种音频格式
- 🖥️ **现代化UI**：基于 Gradio 6.x 的响应式界面设计

## 📦 系统要求

- **Python**: >= 3.10
- **PyTorch**: >= 2.5.0 (推荐 CUDA 12.x)
- **操作系统**: Linux / Windows / macOS
- **显存要求**: 
  - VoxCPM2 模型：约 8GB (FP16)
  - Whisper 模型：约 1.5GB (INT8)
  - **建议显存**: >= 12GB (推荐 RTX 3080 或更高)

## ⬇️ 模型下载指引（重要）

### ⚠️ 必读：模型文件不包含在代码库中

本项目仅包含代码框架，**模型文件需要您自行下载**。请按照以下步骤操作：

### 第一步：下载 VoxCPM2 模型

1. 从 [ModelScope](https://modelscope.cn/models/) 或 [HuggingFace](https://huggingface.co/) 下载 VoxCPM2 模型

2. ⚠️ **重要：文件夹结构说明**
   
   **✅ 正确的目录结构**（文件直接放在 VoxCPM2/ 下）：
   ```
   models/VoxCPM2/
   ├── model.safetensors     # 模型权重文件 (~8GB)
   ├── config.json           # 模型配置
   ├── tokenizer.json        # 分词器
   └── ... (其他配置文件)
   ```
   
   **❌ 错误的目录结构**（多了一层子文件夹）：
   ```
   models/VoxCPM2/           # 错误！
   └── VoxCPM2/              # 不要创建额外的子文件夹！
       ├── model.safetensors
       ├── config.json
       └── tokenizer.json
   ```
   
   **请确保**：模型权重文件（`model.safetensors`, `config.json`, `tokenizer.json` 等）**直接放置**在项目根目录下的 `./models/VoxCPM2/` 文件夹内，**不要创建额外的子文件夹**。

3. 创建目录并放置模型：
   ```bash
   mkdir -p models/VoxCPM2
   # 将下载的模型文件放入 models/VoxCPM2/ 目录
   ```

### 第二步：下载 Whisper 模型（可选，仅极致克隆模式需要）

Whisper 模型会在首次运行时自动下载，也可以手动下载：

**方式一：自动下载（推荐）**
- 首次运行应用时，系统会自动下载 `faster-whisper-base` 模型
- 模型会缓存到：`~/.cache/huggingface/hub/`

**方式二：手动下载**
```bash
# 使用 huggingface-cli 下载
huggingface-cli download Systran/faster-whisper-base --local-dir models/whisper-base

# 或使用 ModelScope
modelscope download --model Systran/faster-whisper-base --local_dir models/whisper-base
```

### 第三步：验证模型文件

运行模型验证脚本，检查文件结构是否正确：

```bash
python -c "
import os
from pathlib import Path

model_path = Path('models/VoxCPM2')
required_files = ['model.safetensors', 'config.json', 'tokenizer.json']

if not model_path.exists():
    print('❌ 模型目录不存在，请先创建：mkdir -p models/VoxCPM2')
elif not model_path.is_dir():
    print('❌ models/VoxCPM2 不是文件夹，请检查')
else:
    files = [f.name for f in model_path.iterdir() if f.is_file()]
    print(f'✅ 模型目录存在，包含 {len(files)} 个文件')
    
    # 检查关键文件
    missing = [f for f in required_files if f not in files]
    if missing:
        print(f'❌ 缺少关键文件: {', '.join(missing)}')
        print('⚠️  请确保文件直接放在 models/VoxCPM2/ 目录下，不要创建子文件夹！')
    else:
        print('✅ 所有关键文件齐全，模型结构正确！')
        print('文件列表:', files[:5], '...' if len(files) > 5 else '')
"
```

## 🚀 安装和运行

### 快速开始（3 步）

```bash
# 1. 克隆项目
git clone <repository-url>
cd modelscope_version

# 2. 安装依赖
pip install -r requirements.txt

# 3. 启动应用
python app.py
```

### 详细安装步骤

#### 1. 安装 Python 依赖

```bash
# 使用 pip
pip install -r requirements.txt

# 或使用 conda
conda install --file requirements.txt
```

#### 2. 安装系统级依赖（音频处理必需）

**Linux (Ubuntu/Debian)**:
```bash
sudo apt-get update
sudo apt-get install -y ffmpeg
```

**macOS**:
```bash
brew install ffmpeg
```

**Windows**:
- 从 [FFmpeg 官网](https://ffmpeg.org/download.html) 下载
- 将 `ffmpeg.exe` 和 `ffprobe.exe` 添加到系统 PATH

#### 3. 验证安装

```bash
# 检查关键依赖
python -c "
import voxcpm, gradio, soundfile, librosa, pydub
print('✅ 所有依赖安装成功！')
print(f'VoxCPM: {voxcpm.__version__}')
print(f'Gradio: {gradio.__version__}')
"

# 检查 ffmpeg
ffmpeg -version
```

### 运行应用

#### 标准运行
```bash
python app.py
```

#### 后台运行（Linux）
```bash
nohup python app.py > app.log 2>&1 &

# 查看日志
tail -f app.log
```

#### GPU 环境运行
```bash
# 确认 CUDA 可用
python -c "import torch; print(f'CUDA: {torch.cuda.is_available()}')"

# 正常运行
python app.py
```

#### CPU 环境运行（修改配置）
编辑 `config.py`：
```python
MODEL_CONFIG = {
    "model_path": "./models/VoxCPM2",
    "device": "cpu",  # 改为 cpu
    "model_version": "VoxCPM2",
    "model_size": "2B",
}
```

## ⚙️ 配置说明

### 主要配置文件：`config.py`

#### 模型配置
```python
MODEL_CONFIG = {
    "model_path": "./models/VoxCPM2",  # 模型路径（相对路径）
    "device": "cuda",                   # 运行设备：cuda 或 cpu
    "model_version": "VoxCPM2",
    "model_size": "2B",                 # 20亿参数
}
```

#### ASR 配置（极致克隆模式）
```python
ASR_CONFIG = {
    "model_size": "Systran/faster-whisper-base",  # Whisper 模型 ID
    "language": "zh",                              # 默认语言
    "model_path": None,                            # 本地路径（None 则自动下载）
    "local_files_only": False,                     # 首次运行设为 False
}
```

#### 音频配置
```python
AUDIO_CONFIG = {
    "sample_rate": 48000,             # 输出采样率（48kHz）
    "max_duration": 60,               # 最大音频时长（秒）
    "min_duration": 1,                # 最小音频时长（秒）
    "max_file_size_mb": 50,           # 最大文件大小（MB）
    "supported_formats": [".wav", ".mp3", ".flac", ".m4a"],  # 支持格式
}
```

#### API 配置
```python
API_CONFIG = {
    "host": "0.0.0.0",    # 服务地址
    "port": 7860,          # 服务端口
    "backup_port": 7861,   # 备用端口
    "debug": False,        # 调试模式
}
```

#### Gradio 配置
```python
GRADIO_CONFIG = {
    "share": False,        # 是否生成公网链接
    "show_error": True,    # 显示错误信息
    "theme": "soft",       # 主题风格
}
```

### 环境变量

**重要：必须在导入 torch 之前设置**

```bash
# Linux/macOS
export TORCHDYNAMO_DISABLE=1
export TORCHINDUCTOR_AUTOGRAD_CACHE=0
export TORCHINDUCTOR_FX_GRAPH_CACHE=0

# Windows (PowerShell)
$env:TORCHDYNAMO_DISABLE="1"
$env:TORCHINDUCTOR_AUTOGRAD_CACHE="0"
$env:TORCHINDUCTOR_FX_GRAPH_CACHE="0"
```

或在代码开头设置（已包含在 config.py 中）：
```python
os.environ["TORCHDYNAMO_DISABLE"] = "1"
os.environ["TORCHINDUCTOR_AUTOGRAD_CACHE"] = "0"
os.environ["TORCHINDUCTOR_FX_GRAPH_CACHE"] = "0"
```

**作用**：禁用 TorchDynamo 编译器，避免 PyTorch 2.12+ 版本的兼容性 bug。

### 依赖版本说明

| 依赖包 | 版本 | 用途 |
|--------|------|------|
| voxcpm | ==2.0.2 | VoxCPM2 模型库 |
| gradio | ==6.12.0 | Web UI 框架 |
| soundfile | ==0.13.1 | 音频文件读写 |
| librosa | ==0.11.0 | 音频特征提取 |
| pydub | ==0.25.1 | MP3/M4A/FLAC 转换 |
| numpy | ==1.26.4 | 数值计算（必须 < 2.0） |
| scipy | ==1.13.1 | 科学计算 |
| faster-whisper | ==1.2.1 | ASR 语音识别 |

## 📁 项目结构

```
modelscope_version/
├── app.py                          # 主启动文件（Gradio 界面）
├── config.py                       # 配置文件
├── requirements.txt                # Python 依赖清单
├── .gitignore                      # Git 忽略文件
├── README.md                       # 项目说明文档
│
├── models/                         # 模型文件目录（需自行下载）
│   ├── VoxCPM2/                   # VoxCPM2 模型
│   │   ├── model.safetensors      # 模型权重
│   │   ├── config.json            # 配置文件
│   │   └── tokenizer.json         # 分词器
│   └── __init__.py
│
├── services/                       # 业务服务层
│   ├── voice_design_v2.py         # 声音设计服务
│   ├── controllable_clone.py      # 可控克隆服务
│   ├── ultimate_clone.py          # 极致克隆服务
│   ├── prompt_engine.py           # 提示词引擎
│   ├── asr_service.py             # ASR 语音识别服务
│   └── __init__.py
│
├── models/                         # 模型封装层
│   ├── voxcpm2_model.py           # VoxCPM2 模型包装器
│   └── __init__.py
│
├── utils/                          # 工具模块
│   ├── audio_processor.py         # 音频处理工具
│   └── __init__.py
│
├── uploads/                        # 上传文件临时目录
│   └── .gitkeep
│
└── outputs/                        # 生成音频输出目录
    └── .gitkeep
```

## ❓ 常见问题

### Q1: 提示 "模型加载失败" 怎么办？
**A**: 检查模型文件是否正确放置在 `./models/VoxCPM2/` 目录，确认包含 `model.safetensors`、`config.json`、`tokenizer.json` 等关键文件。

### Q2: 上传 M4A/FLAC 文件报错？
**A**: 需要安装系统级的 `ffmpeg`。
- Linux: `sudo apt-get install -y ffmpeg`
- macOS: `brew install ffmpeg`
- Windows: 下载并添加到 PATH

### Q3: 显存不足怎么办？
**A**: 
1. 关闭其他占用显存的程序
2. 使用 `device: "cpu"` 运行（速度较慢）
3. 升级显卡或使用云端 GPU 服务

### Q4: 极致克隆模式无法自动识别文本？
**A**: 
1. 检查网络连接（首次需要下载 Whisper 模型）
2. 手动关闭"自动识别"选项，手动输入参考文本
3. 确保参考音频清晰，时长 3-10 秒

### Q5: 音频生成速度慢？
**A**: 
1. 确认使用 GPU 运行（检查 `device: "cuda"`）
2. 参考音频不宜过长（建议 3-10 秒）
3. 生成较长文本时会较慢，属于正常现象

## 📄 许可证

本项目基于 Apache-2.0 开源协议。

## 🙏 致谢

- [VoxCPM2](https://github.com/) - 语音合成模型
- [Gradio](https://www.gradio.app/) - Web UI 框架
- [Faster-Whisper](https://github.com/SYSTRAN/faster-whisper) - 语音识别

---

**提示**：首次运行时会下载模型文件，请耐心等待（VoxCPM2 约 8GB，Whisper-base 约 1.5GB）。后续运行将使用本地缓存，速度更快。
