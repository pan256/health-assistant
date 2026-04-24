"""
知识库 API 路由
初始化知识库、检查状态
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from core.knowledge_base.load_knowledge import initialize_vectorstore, check_vectorstore_status
from core.rag.aliyun_llm import check_aliyun_connection
from core.rag.vectorstore import get_document_count

router = APIRouter()


class KnowledgeStatusResponse(BaseModel):
    initialized: bool
    message: str


class InitResponse(BaseModel):
    success: bool
    message: str
    document_count: int = None


class CountResponse(BaseModel):
    count: int


@router.get("/status", response_model=KnowledgeStatusResponse)
async def get_knowledge_status():
    """获取知识库状态"""
    # 检查阿里云 API 连接
    aliyun_ok, aliyun_msg = check_aliyun_connection()
    if not aliyun_ok:
        return KnowledgeStatusResponse(
            initialized=False,
            message=aliyun_msg
        )

    # 检查向量库状态
    initialized = check_vectorstore_status()

    if initialized:
        return KnowledgeStatusResponse(
            initialized=True,
            message="知识库已初始化"
        )
    else:
        return KnowledgeStatusResponse(
            initialized=False,
            message="知识库尚未初始化"
        )


@router.get("/count", response_model=CountResponse)
async def get_knowledge_count():
    """获取知识库文档总数"""
    count = get_document_count()
    return CountResponse(count=count)


@router.post("/init", response_model=InitResponse)
async def init_knowledge_base():
    """初始化知识库"""
    try:
        # 检查阿里云 API 连接
        aliyun_ok, aliyun_msg = check_aliyun_connection()
        if not aliyun_ok:
            raise HTTPException(status_code=500, detail=aliyun_msg)

        # 初始化向量库
        vectorstore = initialize_vectorstore()

        if vectorstore:
            count = get_document_count()
            return InitResponse(
                success=True,
                message="知识库初始化成功",
                document_count=count
            )
        else:
            raise HTTPException(status_code=500, detail="知识库初始化失败")

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"初始化失败: {str(e)}")