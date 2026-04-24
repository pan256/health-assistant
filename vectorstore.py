"""
向量数据库管理
使用ChromaDB存储文档向量
"""
import chromadb
from chromadb.config import Settings
from langchain_core.documents import Document
from core.rag.embeddings import embed_text, embed_texts
from core.config import ALIYUN_EMBEDDING_MODEL, CHROMA_DB_PATH
import os

_client = None
_collection = None


class DashScopeEmbeddingFunction:
    """自定义嵌入函数，用于 ChromaDB"""

    @classmethod
    def name(cls) -> str:
        return "dashscope"

    def __call__(self, input):
        """嵌入文本列表（ChromaDB 要求参数名为 input）"""
        return embed_texts(input)

    def embed_query(self, query):
        """嵌入单个查询"""
        return embed_text(query)


def ensure_chroma_dir():
    """确保向量库目录存在"""
    os.makedirs(CHROMA_DB_PATH, exist_ok=True)


def get_embedding_function():
    """获取嵌入函数"""
    return DashScopeEmbeddingFunction()


def get_vectorstore():
    """获取 ChromaDB 客户端和集合"""
    global _client, _collection

    if _client is None:
        ensure_chroma_dir()
        _client = chromadb.PersistentClient(path=CHROMA_DB_PATH)

    if _collection is None:
        try:
            _collection = _client.get_or_create_collection(
                name="medical_knowledge",
                embedding_function=get_embedding_function()
            )
        except Exception as e:
            print(f"向量库加载失败: {e}")
            return None

    return _collection


def init_vectorstore(documents: list[Document]):
    """初始化向量数据库（添加文档）"""
    global _client, _collection

    ensure_chroma_dir()
    _client = chromadb.PersistentClient(path=CHROMA_DB_PATH)

    # 删除旧集合（如果存在）
    try:
        _client.delete_collection("medical_knowledge")
    except:
        pass

    _collection = _client.create_collection(
        name="medical_knowledge",
        embedding_function=get_embedding_function()
    )

    # 添加文档
    texts = [doc.page_content for doc in documents]
    ids = [doc.metadata.get('id', str(i)) for i, doc in enumerate(documents)]
    metadatas = [doc.metadata for doc in documents]

    _collection.add(
        documents=texts,
        ids=ids,
        metadatas=metadatas
    )

    print(f"向量库初始化完成，共 {len(documents)} 个文档")
    return _collection


def similarity_search(query: str, k: int = 3):
    """相似度搜索"""
    collection = get_vectorstore()
    if collection:
        results = collection.query(
            query_texts=[query],
            n_results=k
        )

        # 转换为 Document 格式
        documents = []
        if results['documents']:
            for i, text in enumerate(results['documents'][0]):
                metadata = results['metadatas'][0][i] if results['metadatas'] else {}
                documents.append(Document(page_content=text, metadata=metadata))
        return documents
    return []


def has_data():
    """检查向量库是否有数据"""
    collection = get_vectorstore()
    if collection:
        try:
            count = collection.count()
            return count > 0
        except:
            return False
    return False


def add_documents(documents: list[Document], user_id: str = None):
    """增量添加文档到向量库（不删除现有数据）"""
    import uuid
    from datetime import datetime

    collection = get_vectorstore()
    if not collection:
        raise Exception("向量库未初始化")

    texts = [doc.page_content for doc in documents]
    ids = [doc.metadata.get('id') or str(uuid.uuid4()) for doc in documents]

    metadatas = []
    for doc in documents:
        meta = doc.metadata.copy()
        if user_id:
            meta['uploaded_by'] = user_id
        meta['upload_time'] = datetime.now().isoformat()
        metadatas.append(meta)

    collection.add(
        documents=texts,
        ids=ids,
        metadatas=metadatas
    )

    print(f"成功添加 {len(documents)} 个文档到向量库")
    return len(documents)


def get_document_count() -> int:
    """获取向量库中的文档总数"""
    collection = get_vectorstore()
    if collection:
        return collection.count()
    return 0


def get_user_documents(user_id: str) -> dict:
    """获取用户上传的文档列表（按文件名聚合）"""
    collection = get_vectorstore()
    if not collection:
        return {'ids': [], 'documents': [], 'metadatas': []}

    try:
        results = collection.get(
            where={"uploaded_by": user_id}
        )

        # 按文件名聚合
        file_map = {}  # filename -> {ids: [], metadata: {}, upload_time: ''}
        ids = results.get('ids', [])
        metadatas = results.get('metadatas', [])

        for i, doc_id in enumerate(ids):
            metadata = metadatas[i] if i < len(metadatas) else {}
            filename = metadata.get('original_filename', metadata.get('source', '未知'))

            if filename not in file_map:
                file_map[filename] = {
                    'ids': [doc_id],
                    'metadata': metadata,
                    'upload_time': metadata.get('upload_time', '')
                }
            else:
                file_map[filename]['ids'].append(doc_id)
                # 保留最早的上传时间
                existing_time = file_map[filename]['upload_time']
                new_time = metadata.get('upload_time', '')
                if new_time and (not existing_time or new_time < existing_time):
                    file_map[filename]['upload_time'] = new_time

        # 返回聚合后的结果
        aggregated_ids = []
        aggregated_metadatas = []
        for filename, info in file_map.items():
            # 用第一个 chunk 的 ID 作为文件 ID（删除时用所有 ids）
            aggregated_ids.append(info['ids'][0])
            # 在 metadata 中保存所有 chunk IDs，便于删除
            meta = info['metadata'].copy()
            meta['all_chunk_ids'] = info['ids']
            meta['chunk_count'] = len(info['ids'])
            aggregated_metadatas.append(meta)

        return {
            'ids': aggregated_ids,
            'metadatas': aggregated_metadatas
        }
    except Exception:
        return {'ids': [], 'documents': [], 'metadatas': []}


def delete_user_documents(user_id: str, doc_ids: list = None):
    """删除用户上传的文档"""
    collection = get_vectorstore()
    if not collection:
        return

    if doc_ids:
        # doc_ids 可能是聚合后的 ID，需要获取所有 chunk IDs
        results = collection.get(where={"uploaded_by": user_id})
        all_ids_to_delete = []
        all_ids = results.get('ids', [])
        all_metadatas = results.get('metadatas', [])

        for doc_id in doc_ids:
            # 查找这个文档的所有 chunk
            for i, id in enumerate(all_ids):
                if id == doc_id:
                    metadata = all_metadatas[i] if i < len(all_metadatas) else {}
                    filename = metadata.get('original_filename', metadata.get('source', ''))
                    # 删除所有同名的 chunk
                    for j, other_id in enumerate(all_ids):
                        other_meta = all_metadatas[j] if j < len(all_metadatas) else {}
                        other_filename = other_meta.get('original_filename', other_meta.get('source', ''))
                        if other_filename == filename:
                            all_ids_to_delete.append(other_id)
                    break

        if all_ids_to_delete:
            collection.delete(ids=all_ids_to_delete)
    else:
        results = collection.get(where={"uploaded_by": user_id})
        if results['ids']:
            collection.delete(ids=results['ids'])