"""
ASR语音识别模块
使用FunASR进行语音转文字
"""
from funasr import AutoModel
from typing import Dict, List, Optional
import config
import os
import imageio_ffmpeg
import os


class ASRProcessor:
    def __init__(self, model_name: str = None, device: str = None, quantize: bool = None):
        """
        初始化ASR处理器
        :param model_name: 模型名称 (SenseVoiceSmall, paraformer-zh, etc.)
        :param device: 设备 (cpu, cuda)
        :param quantize: 是否使用量化模型
        """
        if model_name is None:
            model_name = config.FUNASR_CONFIG['model']
        if device is None:
            device = config.FUNASR_CONFIG['device']
        if quantize is None:
            quantize = config.FUNASR_CONFIG['quantize']
        
        self.model_name = model_name
        self.device = device
        self.quantize = quantize
        
        # 设置FFmpeg路径，确保FunASR可以使用
        os.environ["FFMPEG_PATH"] = imageio_ffmpeg.get_ffmpeg_exe()
        # 也设置FFMPEG_BINARY环境变量，确保其他库也能找到ffmpeg
        os.environ["FFMPEG_BINARY"] = imageio_ffmpeg.get_ffmpeg_exe()
        
        # 加载模型
        print(f"正在加载FunASR模型 ({model_name})...")
        # 根据FunASR文档，使用正确的参数格式
        # 对于SenseVoiceSmall，需要使用完整的模型路径
        if model_name == "SenseVoiceSmall":
            model_path = "iic/SenseVoiceSmall"
        elif model_name == "paraformer-zh":
            # Paraformer-ZH 中文模型（中等大小，准确度较高）
            model_path = "iic/speech_seaco_paraformer_large_asr_nat-zh-cn-16k-common-vocab8404-pytorch"
        elif model_name == "paraformer-large":
            # Paraformer-Large 大模型（最准确，但需要更多内存）
            model_path = "iic/speech_seaco_paraformer_large_asr_nat-zh-cn-16k-common-vocab8404-pytorch"
            print("注意: paraformer-large 使用与 paraformer-zh 相同的模型路径")
            print("      如需使用更大的模型，请直接指定模型路径")
        else:
            model_path = model_name
            
        self.model = AutoModel(
            model=model_path,
            device=device,
            quantize=quantize,
            disable_update=True  # 禁用自动更新检查
        )
        print("模型加载完成")
    
    def transcribe_audio(self, 
                        audio_path: str, 
                        language: str = None, 
                        task: str = None,
                        return_segments: bool = False) -> Dict:
        """
        转录音频文件
        :param audio_path: 音频文件路径
        :param language: 语言 ('Chinese', 'English', etc.)，None为自动检测
        :param task: 任务 ('transcribe', 'translate')
        :param return_segments: 是否返回分段信息
        :return: 包含转录结果的字典
        """
        print(f"正在转录音频: {audio_path}")
        
        print(f"语言: {language or '自动检测'}, 任务: {task}")
        
        # 执行转录
        if self.model_name == "SenseVoiceSmall":
            # 对于SenseVoiceSmall模型
            try:
                result = self.model.generate(
                    input=audio_path,
                    cache_chunk_on=True
                )
            except Exception as e:
                # 如果直接使用文件路径失败，尝试其他方法
                print(f"直接音频文件处理失败: {e}")
                # 尝试使用其他方式，如加载为numpy数组
                try:
                    import librosa
                    import soundfile as sf
                    # 确保音频文件格式兼容
                    audio_data, sample_rate = librosa.load(audio_path, sr=16000)
                    result = self.model.generate(
                        input=audio_data,
                        cache_chunk_on=True
                    )
                except Exception as librosa_error:
                    print(f"librosa加载失败: {librosa_error}")
                    # 尝试使用pydub转换音频格式
                    try:
                        from pydub import AudioSegment
                        import pydub
                        # 设置FFmpeg路径
                        pydub.AudioSegment.converter = imageio_ffmpeg.get_ffmpeg_exe()
                        pydub.AudioSegment.ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
                        
                        # 获取文件扩展名以确定格式
                        import os
                        file_ext = os.path.splitext(audio_path)[1][1:]  # 去掉点号
                        audio = AudioSegment.from_file(audio_path, format=file_ext)
                        # 导出为wav格式以供处理
                        import tempfile
                        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_wav:
                            audio.export(temp_wav.name, format="wav")
                            result = self.model.generate(
                                input=temp_wav.name,
                                cache_chunk_on=True
                            )
                    except Exception as pydub_error:
                        print(f"pydub处理失败: {pydub_error}")
                        # 如果所有方法都失败，抛出原始错误
                        raise e
            
            # 处理结果 - SenseVoiceSmall会返回包含文本、语言、时间戳等信息的列表
            if isinstance(result, list) and len(result) > 0:
                text = result[0].get("text", "")
                language = result[0].get("lang", "unknown")
            else:
                text = str(result) if result else ""
                language = "unknown"
        else:
            # 对于其他模型，可能有不同的API
            result = self.model.generate(
                audio_path
            )
            
            if isinstance(result, list) and len(result) > 0:
                text = result[0]["text"]
                language = result[0].get("lang", "unknown")
            else:
                text = str(result) if result else ""
                language = "unknown"
        
        if return_segments:
            # FunASR的SenseVoice模型可以提供时间戳信息
            timestamp = result[0].get("timestamp", [])
            segments = []
            if timestamp:
                for i, ts in enumerate(timestamp):
                    segments.append({
                        'id': i,
                        'start': ts[0],
                        'end': ts[1],
                        'text': text.split('\n')[i] if len(text.split('\n')) > i else text
                    })
            else:
                # 如果没有时间戳，则创建一个整体段落
                segments = [{
                    'id': 0,
                    'start': 0,
                    'end': 0,  # 实际时长需要使用其他方法获取
                    'text': text
                }]
            
            return {
                'text': text,
                'segments': segments,
                'language': language
            }
        else:
            return {
                'text': text,
                'language': language
            }
    
    def transcribe_large_audio(self, 
                              audio_path: str, 
                              language: str = None, 
                              task: str = None,
                              chunk_duration: int = 300) -> Dict:  # 300秒 = 5分钟
        """
        转录大音频文件（分段处理，避免重复和不完整问题）
        :param audio_path: 音频文件路径
        :param language: 语言
        :param task: 任务
        :param chunk_duration: 每个分块的持续时间（秒）
        :return: 包含完整转录结果的字典
        """
        import tempfile
        from pydub import AudioSegment
        import pydub
        
        # 设置FFmpeg路径
        pydub.AudioSegment.converter = imageio_ffmpeg.get_ffmpeg_exe()
        pydub.AudioSegment.ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
        
        print(f"开始分段处理长音频文件...")
        
        # 加载音频文件
        file_ext = os.path.splitext(audio_path)[1][1:].lower()
        if file_ext == 'm4a':
            file_ext = 'm4a'
        
        try:
            audio = AudioSegment.from_file(audio_path, format=file_ext)
        except:
            # 如果格式识别失败，尝试自动检测
            audio = AudioSegment.from_file(audio_path)
        
        # 获取音频总时长（毫秒）
        total_duration_ms = len(audio)
        total_duration_sec = total_duration_ms / 1000.0
        chunk_duration_ms = chunk_duration * 1000
        
        print(f"音频总时长: {total_duration_sec:.1f} 秒 ({total_duration_sec/60:.1f} 分钟)")
        print(f"分块大小: {chunk_duration} 秒")
        
        # 计算需要分多少段
        num_chunks = int((total_duration_ms + chunk_duration_ms - 1) // chunk_duration_ms)
        print(f"将分为 {num_chunks} 个片段进行处理")
        
        all_texts = []
        all_segments = []
        temp_files = []
        
        try:
            # 分段处理
            for i in range(num_chunks):
                start_ms = i * chunk_duration_ms
                end_ms = min((i + 1) * chunk_duration_ms, total_duration_ms)
                
                print(f"\n处理片段 {i+1}/{num_chunks} (时间: {start_ms/1000:.1f}s - {end_ms/1000:.1f}s)...")
                
                # 提取音频片段
                chunk_audio = audio[start_ms:end_ms]
                
                # 保存为临时文件
                with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
                    temp_path = temp_file.name
                    temp_files.append(temp_path)
                
                # 导出为WAV格式
                chunk_audio.export(temp_path, format="wav")
                
                # 转录音频片段
                try:
                    chunk_result = self.transcribe_audio(
                        temp_path, 
                        language=language, 
                        task=task,
                        return_segments=True
                    )
                    
                    chunk_text = chunk_result.get('text', '').strip()
                    chunk_segments = chunk_result.get('segments', [])
                    
                    if chunk_text:
                        # 清理重复字符（简单的去重逻辑）
                        # 移除连续重复的字符（超过3个相同字符）
                        import re
                        chunk_text = re.sub(r'(.)\1{3,}', r'\1\1\1', chunk_text)
                        
                        all_texts.append(chunk_text)
                        
                        # 调整时间戳
                        for seg in chunk_segments:
                            seg['start'] += start_ms / 1000.0
                            seg['end'] += start_ms / 1000.0
                            seg['id'] = len(all_segments)
                            all_segments.append(seg)
                        
                        print(f"  片段 {i+1} 转录完成，文本长度: {len(chunk_text)} 字符")
                    else:
                        print(f"  片段 {i+1} 转录结果为空")
                        
                except Exception as e:
                    print(f"  片段 {i+1} 转录失败: {e}")
                    import traceback
                    traceback.print_exc()
                    continue
            
            # 合并所有文本
            full_text = '\n'.join(all_texts)
            
            # 进一步清理重复内容
            # 移除连续重复的句子（简单处理）
            lines = full_text.split('\n')
            cleaned_lines = []
            prev_line = ""
            for line in lines:
                line = line.strip()
                if line and line != prev_line:
                    cleaned_lines.append(line)
                    prev_line = line
            
            full_text = '\n'.join(cleaned_lines)
            
            print(f"\n所有片段处理完成！")
            print(f"总文本长度: {len(full_text)} 字符")
            print(f"总段落数: {len(all_segments)} 段")
            
            return {
                'text': full_text,
                'segments': all_segments,
                'language': language or 'unknown'
            }
            
        finally:
            # 清理临时文件
            for temp_file in temp_files:
                try:
                    if os.path.exists(temp_file):
                        os.unlink(temp_file)
                except:
                    pass
    
    def detect_language(self, audio_path: str) -> str:
        """
        检测音频中的语言
        :param audio_path: 音频文件路径
        :return: 检测到的语言代码
        """
        result = self.model.generate(
            input=audio_path,
        )
        
        detected_lang = result[0].get("lang", "unknown")
        return detected_lang


def transcribe_video_audio(audio_path: str, 
                          model_name: str = "SenseVoiceSmall",
                          language: str = None,
                          task: str = "transcribe") -> str:
    """
    转录音频的便捷函数
    :param audio_path: 音频文件路径
    :param model_name: 模型名称
    :param language: 语言
    :param task: 任务
    :return: 转录文本
    """
    processor = ASRProcessor(model_name=model_name)
    
    result = processor.transcribe_audio(audio_path, language=language, task=task)
    return result['text']


def transcribe_with_segments(audio_path: str,
                            model_name: str = "SenseVoiceSmall",
                            language: str = None,
                            task: str = "transcribe") -> tuple:
    """
    转录音频并返回分段信息的便捷函数
    :param audio_path: 音频文件路径
    :param model_name: 模型名称
    :param language: 语言
    :param task: 任务
    :return: (完整文本, 分段信息)
    """
    processor = ASRProcessor(model_name=model_name)
    
    result = processor.transcribe_audio(audio_path, language=language, task=task, return_segments=True)
    return result['text'], result['segments']