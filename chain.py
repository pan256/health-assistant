"""
LangChain RAG链构建
整合LLM、向量库、提示词
"""
from core.rag.aliyun_llm import stream_query, simple_query
from core.rag.vectorstore import similarity_search, has_data
from core.config import DOCTOR_SYSTEM_PROMPT, TOP_K_RETRIEVAL


# RAG提示词模板
RAG_PROMPT_TEMPLATE = """{system_prompt}

以下是与问题相关的医疗科普知识，请参考这些信息来回答用户的问题：

{context}

历史对话：
{chat_history}

用户问题：{question}

请根据以上信息，用通俗易懂的语言回答用户的问题。如果没有相关知识库内容，请基于你的医学常识谨慎回答，并强调建议咨询专业医生。"""


# 简单对话模板（不使用RAG）
SIMPLE_PROMPT_TEMPLATE = """{system_prompt}

历史对话：
{chat_history}

用户问题：{question}

请用通俗易懂的语言回答用户的问题。"""


def format_docs(docs):
    """格式化检索到的文档"""
    if not docs:
        return "（知识库中暂无相关信息）"
    return "\n\n---\n\n".join(doc.page_content for doc in docs)


def get_rag_context(question: str) -> str:
    """获取 RAG 检索上下文"""
    try:
        docs = similarity_search(question, k=TOP_K_RETRIEVAL)
        return format_docs(docs)
    except Exception:
        return "（知识库中暂无相关信息）"


def build_prompt(question: str, chat_history: str = "", context: str = "") -> str:
    """构建完整的提示词"""
    if context:
        template = RAG_PROMPT_TEMPLATE
    else:
        template = SIMPLE_PROMPT_TEMPLATE

    return template.format(
        system_prompt=DOCTOR_SYSTEM_PROMPT,
        context=context if context else "（知识库中暂无相关信息）",
        chat_history=chat_history if chat_history else "（暂无历史对话）",
        question=question
    )


def query_rag(question: str, chat_history: str = "") -> str:
    """使用RAG链进行查询（非流式）"""
    context = get_rag_context(question) if has_data() else ""
    prompt = build_prompt(question, chat_history, context)

    return simple_query(prompt)


def query_rag_stream(question: str, chat_history: str = ""):
    """流式查询（生成器）"""
    context = get_rag_context(question) if has_data() else ""
    prompt = build_prompt(question, chat_history, context)

    for chunk in stream_query(prompt):
        yield chunk