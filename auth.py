"""
认证 API 路由
用户注册、登录、获取用户信息
"""
from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
import secrets
from core.auth.database import init_db, get_user, create_user, save_token, get_token, delete_token
from core.auth.auth_utils import hash_password, check_password
from core.config import ensure_directories

router = APIRouter()
security = HTTPBearer()

# 初始化数据库
ensure_directories()
init_db()


# 请求模型
class RegisterRequest(BaseModel):
    username: str
    password: str


class LoginRequest(BaseModel):
    username: str
    password: str


# 响应模型
class UserResponse(BaseModel):
    id: int
    username: str
    created_at: str


class AuthResponse(BaseModel):
    success: bool
    message: str
    token: str = None
    user: UserResponse = None


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """获取当前登录用户"""
    token = credentials.credentials
    username = get_token(token)
    if not username:
        raise HTTPException(status_code=401, detail="未登录或 token 已过期")

    user = get_user(username)
    if not user:
        raise HTTPException(status_code=401, detail="用户不存在")

    return user


@router.post("/register", response_model=AuthResponse)
async def register(request: RegisterRequest):
    """用户注册"""
    # 验证输入
    if len(request.username.strip()) < 3:
        raise HTTPException(status_code=400, detail="用户名至少需要3个字符")
    if len(request.password) < 6:
        raise HTTPException(status_code=400, detail="密码至少需要6位")

    # 检查用户是否已存在
    if get_user(request.username.strip()):
        raise HTTPException(status_code=400, detail="用户名已存在")

    # 创建用户
    password_hash = hash_password(request.password)
    if create_user(request.username.strip(), password_hash):
        return AuthResponse(
            success=True,
            message="注册成功"
        )
    else:
        raise HTTPException(status_code=500, detail="注册失败")


@router.post("/login", response_model=AuthResponse)
async def login(request: LoginRequest):
    """用户登录"""
    user = get_user(request.username.strip())

    if user is None:
        raise HTTPException(status_code=401, detail="用户不存在")

    if not check_password(request.password, user['password_hash']):
        raise HTTPException(status_code=401, detail="密码错误")

    # 生成 token
    token = secrets.token_hex(16)
    save_token(token, request.username.strip())

    return AuthResponse(
        success=True,
        message="登录成功",
        token=token,
        user=UserResponse(
            id=user['id'],
            username=user['username'],
            created_at=user['created_at']
        )
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(user: dict = Depends(get_current_user)):
    """获取当前用户信息"""
    return UserResponse(
        id=user['id'],
        username=user['username'],
        created_at=user['created_at']
    )


@router.post("/logout")
async def logout(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """用户登出"""
    token = credentials.credentials
    delete_token(token)
    return {"success": True, "message": "已登出"}