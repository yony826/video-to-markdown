"""
主程序入口
整合所有模块，实现从B站视频到TXT再到Markdown文档的完整流程
"""
import argparse
import os
import tempfile
from bilibili_extractor import extract_bilibili_audio
from audio_processor import process_audio_for_asr
from asr_processor import transcribe_video_audio
from process_improved_transcript import process_with_dashscope, clean_transcript
from bilibili_extractor import BilibiliVideoExtractor
from asr_processor import ASRProcessor


def main():
    parser = argparse.ArgumentParser(description='B站视频转字幕和知识点提取工具')
    parser.add_argument('--url', type=str, required=True, help='B站视频URL')
    parser.add_argument('--output', type=str, help='输出Markdown文件路径')
    parser.add_argument('--txt-output', type=str, help='输出TXT文件路径')
    parser.add_argument('--model', type=str, default='SenseVoiceSmall', 
                       choices=['SenseVoiceSmall', 'paraformer-zh', 'whisper-large-v3'],
                       help='FunASR模型大小')
    parser.add_argument('--language', type=str, default=None, 
                       help='指定语言 (Chinese, English等)，默认为自动检测')
    parser.add_argument('--task', type=str, default='transcribe',
                       choices=['transcribe', 'translate'],
                       help='任务类型 (转录或翻译)')
    parser.add_argument('--api-type', type=str, default='dashscope',
                       choices=['openai', 'dashscope', 'local'],
                       help='内容分析API类型')
    parser.add_argument('--chunk-duration', type=int, default=300,
                       help='长音频分段处理的片段时长（秒），默认300秒（5分钟）')
    parser.add_argument('--output-dir', type=str, default='output', 
                       help='输出文件夹路径，默认为output')
    
    args = parser.parse_args()
    
    # 创建输出文件夹
    output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), args.output_dir)
    os.makedirs(output_dir, exist_ok=True)
    
    # 如果没有指定输出路径，则生成默认路径（在输出文件夹中）
    if not args.output:
        args.output = os.path.join(output_dir, f"bilibili_summary_{int(os.getpid())}.md")
    elif not os.path.isabs(args.output):  # 如果不是绝对路径，则放在输出文件夹中
        args.output = os.path.join(output_dir, args.output)
    
    # 如果没有指定txt输出路径，则生成默认路径（在输出文件夹中）
    if not args.txt_output:
        args.txt_output = os.path.join(output_dir, f"bilibili_transcript_{int(os.getpid())}.txt")
    elif not os.path.isabs(args.txt_output):  # 如果不是绝对路径，则放在输出文件夹中
        args.txt_output = os.path.join(output_dir, args.txt_output)
    
    print(f"开始处理视频: {args.url}")
    print(f"输出文件夹: {output_dir}")
    
    try:
        # 1. 获取视频信息
        print("1. 正在获取视频信息...")
        extractor = BilibiliVideoExtractor()
        video_info = extractor.get_video_info(args.url)
        video_title = video_info.get('title', 'Unknown Title')
        print(f"视频标题: {video_title}")
        
        # 2. 提取音频
        print("2. 正在下载视频并提取音频...")
        with tempfile.TemporaryDirectory() as temp_dir:
            audio_path = extract_bilibili_audio(args.url, output_dir=temp_dir)
            if not audio_path:
                raise Exception("音频提取失败")
            
            print(f"音频提取成功: {audio_path}")
            
            # 3. 预处理音频
            print("3. 正在预处理音频...")
            processed_audio_path = process_audio_for_asr(audio_path)
            print(f"音频预处理完成: {processed_audio_path}")
            
            # 4. 语音转文字 - 复制文件以避免访问冲突
            print("4. 正在进行语音识别...")
            import shutil
            import tempfile as tf  # 避免命名冲突
            # 将音频文件复制到临时位置，避免访问冲突
            with tf.NamedTemporaryFile(suffix=os.path.splitext(processed_audio_path)[1], delete=False) as temp_audio:
                temp_audio_path = temp_audio.name
            shutil.copy2(processed_audio_path, temp_audio_path)
            
            try:
                # 检查音频文件长度，如果是长音频则使用分段处理
                import librosa
                audio_duration, _ = librosa.load(temp_audio_path, sr=16000)
                audio_length_seconds = len(audio_duration) / 16000  # 采样率为16000Hz
                
                print(f"音频时长: {audio_length_seconds:.1f} 秒 ({audio_length_seconds/60:.1f} 分钟)")
                
                if audio_length_seconds > args.chunk_duration:
                    print(f"音频长度超过 {args.chunk_duration} 秒，将使用分段处理...")
                    processor = ASRProcessor(model_name=args.model)
                    result = processor.transcribe_large_audio(
                        temp_audio_path,
                        language=args.language,
                        task=args.task,
                        chunk_duration=args.chunk_duration
                    )
                    transcript = result['text']
                else:
                    transcript = transcribe_video_audio(
                        temp_audio_path,
                        model_name=args.model,
                        language=args.language,
                        task=args.task
                    )
                
                print(f"语音识别完成，转录文本长度: {len(transcript)} 字符")
            finally:
                # 确保临时音频文件被删除
                try:
                    os.unlink(temp_audio_path)
                except:
                    pass  # 如果删除失败，不影响主要流程
            
            # 5. 将转录文本保存到txt文件
            print("5. 正在保存转录文本到txt文件...")
            with open(args.txt_output, 'w', encoding='utf-8') as txt_file:
                txt_file.write(transcript)
            print(f"转录文本已保存到: {args.txt_output}")
            
            # 6. 使用大模型分析txt文件内容并直接生成Markdown
            print("6. 正在运用大模型分析txt文档内容并生成Markdown...")
            cleaned_transcript = clean_transcript(transcript)
            markdown_content = process_with_dashscope(cleaned_transcript)
            
            # 保存结果
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(markdown_content)
            print("内容分析和Markdown生成完成")
            
            print(f"处理完成！转录文本已保存到: {args.txt_output}")
            print(f"整理结果已保存到: {args.output}")
            
    except Exception as e:
        print(f"处理过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()