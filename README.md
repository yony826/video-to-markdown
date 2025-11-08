# 视频转字幕与知识点提取系统

本项目旨在从B站视频中提取音频、转录为文本，并使用大语言模型分析内容，最终生成结构化的知识点总结文档。

## 功能特点

### 核心功能
1. **B站视频提取** - 使用yt-dlp从B站网页提取视频
2. **音频转录** - 使用SenseVoice模型进行ASR处理
3. **内容分析** - 使用DashScope API提取结构化知识点
4. **Markdown输出** - 生成详细的结构化文档
5. **长音频支持** - 自动分段处理长音频文件

### 技术架构
- `main.py` - 主程序入口，整合所有功能
- `bilibili_extractor.py` - B站视频下载和音频提取模块
- `asr_processor.py` - 语音识别模块
- `process_improved_transcript.py` - 内容分析和Markdown生成模块
- `config.py` - 配置文件

## 依赖安装

```bash
pip install -r requirements.txt
```

需要额外设置环境变量：
```bash
DASHSCOPE_API_KEY=your_dashscope_api_key
```

## 使用方法

```bash
python main.py --url "<bilibili_video_url>" --output "<output_file.md>" --txt-output "<transcript_file.txt>" --output-dir "<output_directory>"
```

如果不指定输出文件名，程序将自动创建output目录并生成带进程ID的文件名。

## 项目结构

```
├── main.py                    # 主程序入口
├── bilibili_extractor.py      # B站视频提取模块
├── asr_processor.py           # 语音识别模块
├── process_improved_transcript.py  # 内容分析和Markdown生成模块
├── config.py                 # 配置文件
├── requirements.txt          # 依赖包列表
└── README.md                 # 项目说明文档
```

## 输出格式

生成的Markdown文档包含以下部分：
- 概述：视频内容的简要总结
- 核心知识点：详细的知识点列表及解释
- 关键术语：专业术语定义
- 实践要点：具体操作方法
- 注意事项：使用时需注意的问题
- 总结：内容总结

## 注意事项

1. 确保设置正确的API密钥
2. 确保安装了ffmpeg
3. 对于较长的视频，程序会自动分段处理
4. 转录和分析过程可能需要较长时间

## 适用场景

- 教学视频转文字笔记
- 技术讲座内容整理
- 会议记录摘要生成
- 学习资料整理