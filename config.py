# 配置文件

# B站相关配置
BILIBILI_CONFIG = {
    'headers': {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Referer': 'https://www.bilibili.com/'
    },
    'timeout': 30
}

# FunASR模型配置
FUNASR_CONFIG = {
    'model': 'SenseVoiceSmall',  # 推荐使用SenseVoiceSmall
    'device': 'cpu',  # cpu 或 cuda
    'quantize': True  # 是否使用量化模型以减少内存占用
}

# 内容分析配置
CONTENT_ANALYSIS_CONFIG = {
    'api_type': 'dashscope',  # openai, dashscope 或 local
    'openai_model': 'qwen-max',  # DashScope模型如qwen-max, qwen-plus；OpenAI模型如gpt-3.5-turbo
    'temperature': 0.3,
    'max_tokens': 2000
}

# 输出配置
OUTPUT_CONFIG = {
    'output_dir': './output',
    'subtitle_format': 'srt',  # srt, vtt, txt
    'markdown_template': 'default'
}