"""
音频处理模块
负责音频格式转换、降噪、音量调整等预处理工作，为ASR模型准备音频
"""
import os
from typing import Optional


class AudioProcessor:
    def __init__(self):
        pass
    
    def convert_to_wav(self, input_path: str, output_path: Optional[str] = None) -> str:
        """
        将音频文件转换为WAV格式，适用于ASR模型输入
        :param input_path: 输入音频文件路径
        :param output_path: 输出路径，如果为None则自动生成
        :return: WAV文件路径
        """
        if output_path is None:
            output_path = input_path.rsplit('.', 1)[0] + '.wav'
        
        # 我们将在bilibili_extractor中使用moviepy，这里返回输入路径
        # 因为yt-dlp下载的视频将直接使用moviepy进行音频提取
        return input_path
    
    def preprocess_audio(self, input_path: str, normalize: bool = True) -> str:
        """
        预处理音频文件，准备用于ASR模型
        :param input_path: 输入音频文件路径
        :param normalize: 是否进行音量标准化
        :return: 预处理后的音频文件路径
        """
        # 直接返回输入路径，音频预处理将在bilibili_extractor中完成
        return input_path


def process_audio_for_asr(input_path: str) -> str:
    """
    预处理音频以供ASR模型使用的便捷函数
    :param input_path: 输入音频文件路径
    :return: 处理后的音频文件路径
    """
    processor = AudioProcessor()
    
    # 预处理音频
    processed_path = processor.preprocess_audio(input_path)
    
    return processed_path