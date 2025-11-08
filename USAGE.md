# 项目使用说明

## 环境配置

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 安装FFmpeg
参考 FFMPEG_INSTALLATION.md

### 3. 配置API密钥
```bash
export DASHSCOPE_API_KEY=your_dashscope_api_key_here
```

## 基本使用

### 处理B站视频
```bash
python main.py --url "https://www.bilibili.com/video/BVID" --output output.md --txt-output transcript.txt
```

参数说明：
- `--url`: B站视频URL
- `--output`: 输出Markdown文件路径
- `--txt-output`: 输出转录文本文件路径
- `--model`: ASR模型类型（默认SenseVoiceSmall）
- `--chunk-duration`: 长音频分段时长（秒），默认300秒（5分钟）

## 输出文件说明

### 1. 转录文本文件 (.txt)
- 包含从音频中提取的原始文本
- 已清除ASR标记和噪音

### 2. 分析结果文件 (.md)
- 结构化分析结果，包含以下章节：
  - 概述
  - 核心知识点
  - Agent核心概念
  - 运行模式
  - 实践要点
  - 关键术语
  - 应用案例
  - 注意事项
  - 总结

## 高级使用

### 处理长视频
对于超过5分钟的视频，系统会自动进行分段处理：
```bash
python main.py --url "https://www.bilibili.com/video/BVID" --chunk-duration 600 --output output.md --txt-output transcript.txt
```

### API配置
通过修改 config.py 可以调整API设置：
```python
CONTENT_ANALYSIS_CONFIG = {
    'api_type': 'dashscope',  # 使用DashScope API
    'openai_model': 'qwen-max',  # 模型类型
    'temperature': 0.3,  # 创代温度
    'max_tokens': 2000  # 最大token数
}
```

## Troubleshooting

### 1. FFmpeg错误
如果遇到FFmpeg相关错误：
- 确保已正确安装FFmpeg
- 检查imageio_ffmpeg是否能正确获取FFmpeg路径

### 2. API密钥错误
如果遇到API密钥相关错误：
- 檢查DASHSCOPE_API_KEY环境变量是否设置
- 确认API密钥是否有效

### 3. 音频格式转换失败
- 尝试不同的下载格式
- 檢查moviepy和相关依赖是否正常安装

### 4. 长视频处理缓慢
- 調整chunk-duration参数
- 确保系统有足够的内存资源

## 注意事项

1. 遵活调整分段时长：对于更长的视频，可以适当增加分段时长来提高处理效率
2. API调用频率：注意API提供商的调用频率限制
3. 隐私保护：处理敏感内容时需要特别注意
4. 网络稳定性：确保在网络稳定的情况下运行长视频处理任务