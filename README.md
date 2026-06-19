# Smart Speech System 🎙️

智能语音识别与合成系统 - Smart Speech Recognition & Synthesis System

![项目首页](images/home.png)

## 项目简介

本系统是一个功能完整的语音处理平台，集成了语音识别(ASR)、语音合成(TTS)、实时语音识别(Vosk)、自然语言处理(NLP)、情感分析、字幕生成等多项功能。

## 功能特性

- **📝 智能听写 (ASR)**: 上传音频文件，自动识别并生成文本
- **🔥 实时语音识别 (Vosk)**: 实时麦克风语音识别与翻译
- **🗣️ 语音合成 (TTS)**: 文本转语音，支持多种发音人
- **📚 批量数据处理**: 批量识别音频文件并导出CSV
- **🎨 音频可视化**: 波形图、频谱图、MFCC特征图
- **🔍 NLP分析**: 关键词提取、词频统计、智能摘要
- **😊 情感分析**: 文本情感分类与情绪词汇检测
- **📝 字幕生成**: 自动生成SRT字幕文件

## 技术栈

| 模块 | 技术 | 说明 |
|------|------|------|
| 前端框架 | Streamlit | 快速构建Web应用 |
| 语音识别 | OpenAI Whisper | 多语言语音识别模型 |
| 实时识别 | Vosk | 离线实时语音识别引擎 |
| 语音合成 | Edge-TTS | 微软Edge神经网络语音合成 |
| NLP | jieba | 中文分词与关键词提取 |
| 情感分析 | SnowNLP | 中文情感分析库 |
| 翻译 | deep-translator | 多语言翻译 |

## 数据集

本项目使用 [THCHS-30](http://www.thcsl.tsinghua.edu.cn/zh-cn/publish/csl/resource-5.html) 清华中文语音数据集进行测试和评估。

### THCHS-30 简介

- **开发者**: 清华大学
- **语言**: 中文 (普通话)
- **规模**: 约 30 小时录音数据
- **采样率**: 16kHz
- **格式**: WAV

### 数据集下载

```bash
# 方式1: 从官网下载
# 访问 http://www.thcsl.tsinghua.edu.cn/zh-cn/publish/csl/resource-5.html

# 方式2: 使用脚本下载 (如有)
# 将数据集放到 datasets/data_thchs30/ 目录下
```

### 数据集结构

```
datasets/
└── data_thchs30/
    └── data/
        ├── A11_0.wav
        ├── A11_1.wav
        ├── ...
        └── *.wav
```

## 模型说明

### Vosk 中文模型

本项目使用 `vosk-model-cn-0.22` 中文模型进行实时语音识别：

- **模型大小**: ~1.3GB
- **语言**: 中文普通话
- **识别率**: 95%+ (标准普通话)
- **下载**: [Vosk Models](https://alphacephei.com/vosk/models)

### Whisper 模型

默认使用 `medium` 模型，支持多语言识别：

| 模型 | 参数量 | 显存需求 | 速度 | 准确率 |
|------|--------|----------|------|--------|
| tiny | 39M | ~1GB | 最快 | 低 |
| base | 74M | ~1GB | 快 | 中 |
| small | 244M | ~2GB | 中等 | 较高 |
| medium | 769M | ~5GB | 较慢 | 高 |
| large | 1550M | ~10GB | 最慢 | 最高 |

## 项目结构

```
speech/
├── src/                        # 源代码目录
│   ├── __init__.py
│   ├── config.py               # 配置文件
│   ├── services/               # 业务服务层
│   │   ├── asr.py              # 语音识别服务 (Whisper)
│   │   ├── tts.py              # 语音合成服务 (Edge-TTS)
│   │   ├── vosk.py             # 实时识别服务 (Vosk)
│   │   ├── translation.py      # 翻译服务
│   │   ├── nlp.py              # NLP服务 (jieba)
│   │   ├── emotion.py          # 情感分析服务 (SnowNLP)
│   │   ├── subtitle.py         # 字幕生成服务
│   │   ├── visualization.py    # 音频可视化服务
│   │   └── batch.py            # 批量处理服务
│   └── ui/
│       ├── __init__.py
│       └── app.py              # Streamlit UI主程序
├── models/                     # 模型文件目录
│   └── vosk-model-cn-0.22/     # Vosk中文模型
├── datasets/                   # 数据集目录
│   └── data_thchs30/           # THCHS-30中文语音数据集
├── temp/                       # 临时文件目录
├── speech_venv/                # Python虚拟环境
├── requirements.txt            # 依赖包列表
├── run.py                      # 启动脚本
├── .gitignore                  # Git忽略文件
└── README.md                   # 项目说明文档
```

## 快速开始

### 1. 环境要求

- **Python**: 3.8 - 3.11
- **操作系统**: Windows / Linux / macOS
- **显存**: 建议 4GB+ (用于 Whisper medium 模型)
- **硬盘空间**: 约 5GB (模型 + 数据集)

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 下载模型

从 [Vosk Models](https://alphacephei.com/vosk/models) 下载中文模型，并解压到 `models/` 目录。

### 3. 运行应用

```bash
streamlit run src/ui/app.py
```

或使用启动脚本：

```bash
python run.py
```

## 使用说明

1. **ASR模式**: 上传音频文件，点击"开始全面分析"
2. **Vosk模式**: 点击"开始识别"进行实时语音识别
3. **TTS模式**: 输入文本，选择发音人，点击"开始合成"
4. **批量处理**: 输入音频文件夹路径，点击"开始批量处理"

## 配置说明

编辑 `src/config.py` 修改以下配置：

- `WHISPER_MODEL_SIZE`: Whisper模型大小 (tiny/base/small/medium/large)
- `WHISPER_DEVICE`: 计算设备 (cpu/cuda)
- `DEFAULT_VOICE`: 默认TTS发音人

## 许可证

MIT License

## 开发团队

- **开发者**: PartJava AI Team
