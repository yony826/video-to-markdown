"""
使用DashScope API处理转录文本文件并生成结构化Markdown文档
提供clean_transcript、process_with_dashscope和process_transcript_file函数
用于清理文本、调用API分析内容和处理完整文件流程
"""
import os
import re
from dashscope import Generation


def clean_transcript(transcript: str) -> str:
    """
    清理转录文本，移除ASR标记和其他干扰字符
    """
    # 移除ASR标记，如 <|zh|><|NEUTRAL|><|Speech|><|woitn|>
    cleaned = re.sub(r'<\|.*?\|>', '', transcript)
    
    # 移除多余的空格和换行
    cleaned = re.sub(r'\s+', ' ', cleaned)
    
    # 修复一些常见的转录错误
    cleaned = cleaned.replace('pro', 'Pro')
    cleaned = cleaned.replace('gpt', 'GPT')
    cleaned = cleaned.replace('a i', 'AI')
    cleaned = cleaned.replace('pro出b', 'Pro')
    cleaned = cleaned.replace('japro', 'JAPRO')
    
    # 返回清理后的文本
    return cleaned.strip()


def process_with_dashscope(transcript: str) -> str:
    """
    使用DashScope API处理文本并返回结构化Markdown内容
    """
    # 设置API密钥
    api_key = os.getenv('DASHSCOPE_API_KEY')
    if not api_key:
        api_key = input("请输入DashScope API密钥: ")
        os.environ['DASHSCOPE_API_KEY'] = api_key
    
    from dashscope import Generation
    Generation.api_key = api_key
    
    prompt = f"""
    请仔细分析以下转录文本，并将其整理为结构化的Markdown文档：

    转录文本：
    {transcript}

    请按照以下要求进行整理：
    1. **去除口头语言**：删除所有语气词、重复表达、无意义的填充词
    2. **保留核心内容**：保留所有有价值的技术信息、概念解释、实现方法等
    3. **结构化组织**：根据文本的实际内容主题，按以下格式组织内容

    请按以下格式输出：
    # 概述
    简要总结文本的核心概念和主要内容（5-8句话）

    ## 核心知识点
    列出10-15个关键知识点，每个包含：
    - 知识点标题：简洁明了
    - 详细解释：具体说明概念、原理或应用场景

    ## 关键概念
    详细解释文本中的核心概念和技术术语

    ## 实现方法
    详细说明文本中提到的实践策略或技术实现方法

    ## 实践要点
    列出实际应用中需要注意的具体实践方法和步骤

    ## 关键术语
    解释文中提到的重要专业术语

    ## 应用案例
    说明文本中提到的实际应用案例

    ## 注意事项
    列出文本中提到的问题和限制

    ## 总结
    概括文本的主要观点和价值
    """

    messages = [
        {"role": "system", "content": "你是一个专业的技术内容分析师，擅长将技术讲座转录文本整理为结构化的学习资料。"},
        {"role": "user", "content": prompt}
    ]

    response = Generation.call(
        model="qwen-max",
        messages=messages,
        result_format='message',
        temperature=0.3
    )

    if response.status_code == 200:
        return response.output.choices[0].message.content
    else:
        raise Exception(f"API调用失败: {response.code}, {response.message}")


def process_transcript_file(input_file: str, output_file: str) -> bool:
    """
    处理转录文件的便捷函数
    :param input_file: 输入文件路径
    :param output_file: 输出文件路径
    :return: 处理是否成功
    """
    # 检查输入文件是否存在
    if not os.path.exists(input_file):
        print(f"错误: 找不到输入文件 {input_file}")
        return False
    
    # 读取转录文本
    print("正在读取转录文本...")
    with open(input_file, 'r', encoding='utf-8') as f:
        transcript = f.read()
    
    # 清理文本
    print("正在清理文本...")
    cleaned_transcript = clean_transcript(transcript)
    
    # 使用DashScope API处理内容
    print("正在使用DashScope API分析内容...")
    try:
        result = process_with_dashscope(cleaned_transcript)
        
        # 保存结果
        print("正在保存结果...")
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(result)
        
        print(f"处理完成！结果已保存到: {output_file}")
        return True
        
    except Exception as e:
        print(f"处理过程中出现错误: {e}")
        return False


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 3:
        print("用法: python process_improved_transcript.py <输入文件> <输出文件>")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    success = process_transcript_file(input_file, output_file)
    
    if success:
        print("处理完成！")
    else:
        print("处理失败！")