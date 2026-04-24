"""
FastAPI 后端入口
医疗科普 RAG 系统 API
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sys
import os

# 添加项目根目录到 Python 路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# 导入路由
from backend.routers import auth, chat, knowledge, upload

# 创建 FastAPI 应用
app = FastAPI(
    title="医疗科普 RAG 系统",
    description="基于阿里云百炼的医疗科普问答 API",
    version="2.0.0"
)

# CORS 配置（允许前端跨域访问）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制为具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(chat.router, prefix="/api/chat", tags=["聊天"])
app.include_router(knowledge.router, prefix="/api/knowledge", tags=["知识库"])
app.include_router(upload.router, prefix="/api/upload", tags=["文件上传"])


@app.get("/")
async def root():
    """API 根路径"""
    return {"message": "医疗科普 RAG 系统 API", "version": "2.0.0"}


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}