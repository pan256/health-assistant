"""
认证工具函数
密码哈希和验证
"""
import bcrypt
import hashlib


def hash_password(password: str) -> str:
    """生成密码哈希"""
    try:
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    except Exception as e:
        print(f"密码哈希失败: {e}")
        # 备用方案：使用简单哈希
        return hashlib.sha256(password.encode('utf-8')).hexdigest()


def check_password(password: str, hashed_password: str) -> bool:
    """验证密码"""
    if not password or not hashed_password:
        return False

    try:
        # 尝试bcrypt验证
        return bcrypt.checkpw(
            password.encode('utf-8'),
            hashed_password.encode('utf-8')
        )
    except ValueError:
        # 如果bcrypt失败，尝试SHA256验证（备用）
        simple_hash = hashlib.sha256(password.encode('utf-8')).hexdigest()
        return simple_hash == hashed_password
    except Exception as e:
        print(f"密码验证失败: {e}")
        return False