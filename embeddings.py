"""
嵌入模型配置
使用阿里云百炼 DashScope 嵌入模型
"""
import dashscope
from dashscope import TextEmbedding
from core.config import ALIYUN_API_KEY, ALIYUN_EMBEDDING_MODEL

# 设置dashscope API Key
dashscope.api_key = ALIYUN_API_KEY

_embeddings = None


def get_embeddings():
    """获取嵌入模型实例（直接使用 dashscope）"""
    global _embeddings
    return _embeddings


def embed_text(text: str) -> list:
    """嵌入单个文本"""
    response = TextEmbedding.call(
        model=ALIYUN_EMBEDDING_MODEL,
        input=text,
        dashscope_api_key=ALIYUN_API_KEY
    )
    if response.status_code == 200:
        return response.output['embeddings'][0]['embedding']
    raise Exception(f"嵌入失败: {response.message}")


def embed_texts(texts: list) -> list:
    """嵌入多个文本"""
    response = TextEmbedding.call(
        model=ALIYUN_EMBEDDING_MODEL,
        input=texts,
        dashscope_api_key=ALIYUN_API_KEY
    )
    if response.status_code == 200:
        return [item['embedding'] for item in response.output['embeddings']]
    raise Exception(f"嵌入失败: {response.message}")