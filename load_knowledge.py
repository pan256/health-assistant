"""
知识库加载脚本
将JSON数据转换为LangChain文档并存入向量库
"""
import json
import os

from langchain_core.documents import Document
from core.rag.vectorstore import init_vectorstore, has_data
from core.config import KNOWLEDGE_BASE_PATH


def load_knowledge_base():
    """加载知识库JSON文件"""
    if not os.path.exists(KNOWLEDGE_BASE_PATH):
        print(f"知识库文件不存在: {KNOWLEDGE_BASE_PATH}")
        return []

    with open(KNOWLEDGE_BASE_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)

    return data.get('knowledge_base', [])


def create_documents_from_knowledge(knowledge_items: list):
    """将知识条目转换为LangChain文档"""
    documents = []

    for item in knowledge_items:
        # 创建文档内容，包含标题、分类和完整内容
        content = f"【{item['category']}】{item['title']}\n\n{item['content']}"

        # 创建元数据
        metadata = {
            'id': item.get('id', ''),
            'category': item.get('category', ''),
            'title': item.get('title', ''),
            'keywords': ','.join(item.get('keywords', []))
        }

        doc = Document(page_content=content, metadata=metadata)
        documents.append(doc)

    return documents


def initialize_vectorstore():
    """初始化向量数据库，加载知识库"""
    print("=" * 50)
    print("正在初始化知识库...")
    print("=" * 50)

    # 加载知识
    knowledge_items = load_knowledge_base()
    if not knowledge_items:
        print("警告：知识库数据为空")
        return None

    print(f"[OK] 加载了 {len(knowledge_items)} 条知识")

    # 创建文档
    documents = create_documents_from_knowledge(knowledge_items)
    print(f"[OK] 创建了 {len(documents)} 个文档")

    # 初始化向量库
    print("正在构建向量索引（首次运行可能需要几分钟）...")
    vectorstore = init_vectorstore(documents)
    print("[OK] 向量数据库初始化完成！")

    return vectorstore


def check_vectorstore_status():
    """检查向量数据库状态"""
    try:
        return has_data()
    except Exception as e:
        print(f"检查向量库状态失败: {e}")
        return False


def auto_initialize():
    """自动初始化（如果需要）"""
    if not check_vectorstore_status():
        print("向量库未初始化，正在自动初始化...")
        initialize_vectorstore()
    else:
        print("向量库已存在数据")


if __name__ == "__main__":
    # 直接运行此脚本可初始化向量库
    initialize_vectorstore()