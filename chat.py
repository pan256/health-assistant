"""
聊天 API 路由
发送消息、获取历史、管理会话
"""
from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from core.chat_history.history_manager import ChatHistoryManager
from core.rag.chain import query_rag, query_rag_stream
from backend.routers.auth import get_current_user

router = APIRouter()
security = HTTPBearer()


# 请求/响应模型
class MessageRequest(BaseModel):
    content: str
    session_id: Optional[str] = None


class MessageResponse(BaseModel):
    role: str
    content: str
    timestamp: str
    session_id: str


class ChatResponse(BaseModel):
    success: bool
    message: str
    response: Optional[str] = None


class SessionInfo(BaseModel):
    id: str
    first_message: str
    timestamp: str
    message_count: int


class NewSessionResponse(BaseModel):
    session_id: str


@router.post("/message", response_model=ChatResponse)
async def send_message(
    request: MessageRequest,
    user: dict = Depends(get_current_user)
):
    """发送消息并获取 AI 回复（非流式）"""
    username = user['username']
    history_manager = ChatHistoryManager(username)

    # 确定会话 ID
    session_id = request.session_id or datetime.now().strftime("%Y%m%d_%H%M%S")

    # 先获取历史上下文（在保存当前消息之前）- 取最近50条消息
    history_context = history_manager.get_formatted_history_for_rag(session_id, limit=50)

    # 然后保存用户消息
    history_manager.add_message('user', request.content, session_id)

    # 调用 RAG 生成回复
    try:
        response = query_rag(request.content, history_context)

        # 保存 AI 回复
        history_manager.add_message('assistant', response, session_id)

        return ChatResponse(
            success=True,
            message="回复成功",
            response=response
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成回复失败: {str(e)}")


@router.post("/stream")
async def send_message_stream(
    request: MessageRequest,
    user: dict = Depends(get_current_user)
):
    """发送消息并获取流式 AI 回复"""
    username = user['username']
    history_manager = ChatHistoryManager(username)

    # 确定会话 ID
    session_id = request.session_id or datetime.now().strftime("%Y%m%d_%H%M%S")

    # 先获取历史上下文（在保存当前消息之前）- 取最近50条消息
    history_context = history_manager.get_formatted_history_for_rag(session_id, limit=50)

    # 调试日志
    print(f"[DEBUG] 用户: {username}, 会话: {session_id}")
    print(f"[DEBUG] 历史长度: {len(history_context)} 字符")
    print(f"[DEBUG] 历史内容: {history_context[:200] if history_context else '(空)'}")

    # 然后保存用户消息
    history_manager.add_message('user', request.content, session_id)

    # 使用迭代器包装，在结束后保存完整回复
    def stream_with_save():
        response_text = ""
        for chunk in query_rag_stream(request.content, history_context):
            response_text += chunk
            yield f"data: {chunk}\n\n"
        yield "data: [DONE]\n\n"
        # 流结束后保存完整回复
        history_manager.add_message('assistant', response_text, session_id)

    return StreamingResponse(
        stream_with_save(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


@router.get("/history/{session_id}", response_model=List[MessageResponse])
async def get_session_history(
    session_id: str,
    user: dict = Depends(get_current_user)
):
    """获取指定会话的历史消息"""
    username = user['username']
    history_manager = ChatHistoryManager(username)

    messages = history_manager.get_session_history(session_id)

    return [
        MessageResponse(
            role=msg['role'],
            content=msg['content'],
            timestamp=msg['timestamp'],
            session_id=msg['session_id']
        )
        for msg in messages
    ]


@router.get("/sessions", response_model=List[SessionInfo])
async def get_all_sessions(user: dict = Depends(get_current_user)):
    """获取用户所有会话列表"""
    username = user['username']
    history_manager = ChatHistoryManager(username)

    sessions = history_manager.get_all_sessions()

    return [
        SessionInfo(
            id=s['id'],
            first_message=s['first_message'],
            timestamp=s['timestamp'],
            message_count=s['message_count']
        )
        for s in sessions
    ]


@router.post("/session", response_model=NewSessionResponse)
async def create_new_session(user: dict = Depends(get_current_user)):
    """创建新会话"""
    session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    return NewSessionResponse(session_id=session_id)


@router.delete("/session/{session_id}")
async def delete_session(
    session_id: str,
    user: dict = Depends(get_current_user)
):
    """删除指定会话"""
    username = user['username']
    history_manager = ChatHistoryManager(username)
    history_manager.clear_session(session_id)

    return {"success": True, "message": "会话已删除"}


@router.delete("/history/{session_id}")
async def clear_session_history(
    session_id: str,
    user: dict = Depends(get_current_user)
):
    """清空指定会话的历史消息"""
    username = user['username']
    history_manager = ChatHistoryManager(username)
    history_manager.clear_session(session_id)

    return {"success": True, "message": "对话历史已清空"}