"""
B站视频信息提取与下载模块
使用yt-dlp库来处理B站视频下载
"""
import os
import yt_dlp
from typing import Dict, Optional
import requests
import config
from moviepy.video.io.VideoFileClip import VideoFileClip
import tempfile
import imageio_ffmpeg


class BilibiliVideoExtractor:
    def __init__(self):
        self.headers = config.BILIBILI_CONFIG['headers']
        self.timeout = config.BILIBILI_CONFIG['timeout']
    
    def get_video_info(self, url: str) -> Dict:
        """
        获取B站视频信息
        :param url: B站视频URL
        :return: 视频信息字典
        """
        ydl_opts = {
            'skip_download': True,  # 只获取信息，不下载
            'extract_flat': True,   # 只提取基本信息
            'quiet': True,
            'headers': self.headers
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                return info
        except Exception as e:
            print(f"获取视频信息失败: {e}")
            return {}
    
    def download_video(self, url: str, output_path: str = "./downloads/") -> Optional[str]:
        """
        下载B站视频
        :param url: B站视频URL
        :param output_path: 输出路径
        :return: 下载后的视频文件路径，失败返回None
        """
        # 确保输出目录存在
        os.makedirs(output_path, exist_ok=True)
        
        ydl_opts = {
            'outtmpl': os.path.join(output_path, '%(title)s.%(ext)s'),
            'headers': self.headers,
            'format': 'bestaudio/best[ext=m4a]/best[height<=720][ext=mp4]/best[height<=720]/best[ext=mp4]/best',  # 优先下载音频格式，避免需要合并
            'postprocessors': [{
                'key': 'FFmpegVideoConvertor',
                'preferedformat': 'mp3',  # 转换为音频格式
            }],
            'postprocessor_args': {
                'key': 'FFmpegVideoConvertor',
                'ffmpeg_location': imageio_ffmpeg.get_ffmpeg_exe(),  # 指定ffmpeg路径
            },
            'socket_timeout': 60,  # 增加网络超时时间
            'connect_timeout': 60,
            'read_timeout': 60
        }
        
        try:
            # 设置FFmpeg路径
            ydl_opts['ffmpeg_location'] = imageio_ffmpeg.get_ffmpeg_exe()
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)
                
                # 如果文件名没有扩展名，手动添加
                if '.' not in filename:
                    filename += '.mp4'
                
                return filename
        except Exception as e:
            print(f"下载视频失败: {e}")
            return None
    
    def extract_audio(self, video_path: str, output_path: str = None) -> Optional[str]:
        """
        从视频文件中提取音频，并转换为Whisper所需的格式
        :param video_path: 视频文件路径
        :param output_path: 音频输出路径
        :return: 音频文件路径，失败返回None
        """
        if output_path is None:
            output_path = video_path.replace('.mp4', '.wav')
        
        try:
            video = VideoFileClip(video_path)
            audio = video.audio
            
            # 导出为WAV格式，设置为Whisper推荐的参数 (16kHz, 单声道)
            audio.write_audiofile(output_path, format='wav', fps=16000, verbose=False, logger=None)
            
            audio.close()
            video.close()
            
            return output_path
        except Exception as e:
            print(f"提取音频失败: {e}")
            return None


def extract_bilibili_audio(url: str, output_dir: str = "./temp/") -> Optional[str]:
    """
    从B站视频链接直接提取音频的便捷函数
    :param url: B站视频URL
    :param output_dir: 临时输出目录
    :return: 音频文件路径
    """
    extractor = BilibiliVideoExtractor()
    
    # 创建临时目录
    os.makedirs(output_dir, exist_ok=True)
    
    # 首先尝试下载音频格式（不使用ffmpeg后处理器）
    ydl_opts = {
        'outtmpl': os.path.join(output_dir, '%(title)s.%(ext)s'),
        'headers': extractor.headers,
        'format': 'bestaudio/best[ext=m4a]/best[ext=m4a]/best[height<=720][ext=mp4]/best[height<=720]/best[ext=mp4]/best',  # 不使用postprocessor
        'socket_timeout': 60,  # 增加网络超时时间
        'connect_timeout': 60,
        'read_timeout': 60,
        'ffmpeg_location': imageio_ffmpeg.get_ffmpeg_exe(),  # 指定ffmpeg路径
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            
            # 如果下载的是视频文件，提取音频
            if filename.lower().endswith(('.mp4', '.flv', '.webm', '.mkv', '.avi')):
                audio_path = extractor.extract_audio(filename)
                try:
                    os.remove(filename)  # 删除原视频文件
                except:
                    pass
                return audio_path
            else:
                # 如果下载的是音频格式（如m4a），先转换为WAV格式以供Whisper使用
                if filename.lower().endswith('.m4a'):
                    # 使用moviepy将m4a转换为WAV格式
                    try:
                        # 设置FFmpeg路径
                        import moviepy.config as conf
                        conf.FFMPEG_BINARY = imageio_ffmpeg.get_ffmpeg_exe()
                        
                        audio_clip = VideoFileClip(filename).audio
                        wav_filename = filename.rsplit('.', 1)[0] + '.wav'
                        audio_clip.write_audiofile(wav_filename, format='wav', fps=16000, verbose=False, logger=None)
                        audio_clip.close()
                        
                        # 删除原始m4a文件
                        os.remove(filename)
                        
                        return wav_filename
                    except Exception as e:
                        print(f"音频格式转换失败: {e}")
                        return filename  # 返回原始文件
                else:
                    return filename
                
    except Exception as e:
        print(f"下载音频失败: {e}")
        # 如果优先音频下载失败，尝试下载视频再提取
        video_path = extractor.download_video(url, output_dir)
        if not video_path:
            return None
        
        # 提取音频
        audio_path = extractor.extract_audio(video_path)
        
        # 删除视频文件，只保留音频
        try:
            os.remove(video_path)
        except:
            pass  # 如果删除失败，不影响主要流程
        
        return audio_path


if __name__ == "__main__":
    # 测试代码
    url = input("请输入B站视频URL: ")
    print("正在下载视频并提取音频...")
    
    audio_path = extract_bilibili_audio(url)
    if audio_path:
        print(f"音频提取成功: {audio_path}")
    else:
        print("音频提取失败")