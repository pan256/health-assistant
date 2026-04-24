"""
阿里云百炼 LLM封装
使用通义千问模型
"""
import dashscope
from dashscope import Generation
from core.config import ALIYUN_API_KEY, ALIYUN_LLM_MODEL

# 设置dashscope API Key
dashscope.api_key = ALIYUN_API_KEY

_llm = None


def get_aliyun_llm():
    """获取阿里云通义千问 LLM实例"""
    global _llm
    # 直接返回配置，不使用 LangChain wrapper
    return {
        'model': ALIYUN_LLM_MODEL,
        'api_key': ALIYUN_API_KEY
    }


def check_aliyun_connection():
    """检查阿里云API是否可用"""
    try:
        response = Generation.call(
            model=ALIYUN_LLM_MODEL,
            prompt='你好',
            dashscope_api_key=ALIYUN_API_KEY
        )
        if response.status_code == 200:
            return True, "阿里云API连接正常"
        return False, f"阿里云API连接失败: {response.message}"
    except Exception as e:
        return False, f"阿里云API连接失败: {str(e)}"


def simple_query(prompt: str) -> str:
    """简单查询（不使用RAG，直接调用LLM）"""
    try:
        response = Generation.call(
            model=ALIYUN_LLM_MODEL,
            prompt=prompt,
            dashscope_api_key=ALIYUN_API_KEY,
            result_format='message'
        )
        if response.status_code == 200:
            return response.output.choices[0].message.content
        return f"生成回复失败: {response.message}"
    except Exception as e:
        return f"生成回复失败: {str(e)}"


def stream_query(prompt: str):
    """流式查询（生成器）- 按句子片段返回，更流畅"""
    try:
        responses = Generation.call(
            model=ALIYUN_LLM_MODEL,
            prompt=prompt,
            dashscope_api_key=ALIYUN_API_KEY,
            result_format='message',
            stream=True,
            incremental_output=True
        )

        buffer = ""
        # 句子分隔符（遇到这些就输出）
        separators = ['。', '！', '？', '，', '；', '.', '!', '?', ',', ';', '\n']

        for response in responses:
            if response.status_code == 200:
                content = response.output.choices[0].message.content or ""
                if content:
                    buffer += content

                    # 检查是否有句子分隔符
                    for sep in separators:
                        if sep in buffer:
                            # 找到分隔符位置，输出到分隔符为止
                            idx = buffer.rfind(sep) + 1
                            yield buffer[:idx]
                            buffer = buffer[idx:]
                            break

                    # 缓冲区太长也输出
                    if len(buffer) >= 20:
                        yield buffer
                        buffer = ""

        # 输出剩余内容
        if buffer:
            yield buffer

    except Exception as e:
        yield f"生成回复失败: {str(e)}"