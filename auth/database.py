"""
用户数据库管理
使用SQLite存储用户信息
"""
import sqlite3
import os
from datetime import datetime
from core.config import USERS_DB_PATH

USERS_DIR = os.path.dirname(USERS_DB_PATH)


def ensure_db_dir():
    """确保数据库目录存在"""
    os.makedirs(USERS_DIR, exist_ok=True)


def get_db_connection():
    """获取数据库连接"""
    ensure_db_dir()
    conn = sqlite3.connect(USERS_DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """初始化用户数据库"""
    ensure_db_dir()
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tokens (
            token TEXT PRIMARY KEY,
            username TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (username) REFERENCES users(username)
        )
    ''')

    conn.commit()
    conn.close()
    print(f"数据库初始化完成: {USERS_DB_PATH}")


def get_user(username: str) -> dict:
    """根据用户名获取用户信息"""
    if not username:
        return None

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()
        conn.close()

        if user:
            return {
                'id': user['id'],
                'username': user['username'],
                'password_hash': user['password_hash'],
                'created_at': user['created_at'],
                'last_login': user['last_login']
            }
        return None
    except Exception as e:
        print(f"获取用户失败: {e}")
        return None


def create_user(username: str, password_hash: str) -> bool:
    """创建新用户"""
    if not username or not password_hash:
        return False

    try:
        ensure_db_dir()
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            'INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)',
            (username, password_hash, datetime.now().isoformat())
        )

        conn.commit()
        conn.close()
        print(f"用户创建成功: {username}")
        return True
    except sqlite3.IntegrityError:
        print(f"用户名已存在: {username}")
        return False
    except Exception as e:
        print(f"创建用户失败: {e}")
        return False


def update_last_login(username: str):
    """更新最后登录时间"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE users SET last_login = ? WHERE username = ?',
            (datetime.now().isoformat(), username)
        )
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"更新登录时间失败: {e}")


def get_all_users():
    """获取所有用户（用于调试）"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT username FROM users')
        users = cursor.fetchall()
        conn.close()
        return [u['username'] for u in users]
    except Exception:
        return []


def save_token(token: str, username: str) -> bool:
    """保存 token 到数据库"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT OR REPLACE INTO tokens (token, username, created_at) VALUES (?, ?, ?)',
            (token, username, datetime.now().isoformat())
        )
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"保存 token 失败: {e}")
        return False


def get_token(token: str) -> str:
    """根据 token 获取用户名"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT username FROM tokens WHERE token = ?', (token,))
        result = cursor.fetchone()
        conn.close()
        if result:
            return result['username']
        return None
    except Exception as e:
        print(f"获取 token 失败: {e}")
        return None


def delete_token(token: str) -> bool:
    """删除 token"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM tokens WHERE token = ?', (token,))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"删除 token 失败: {e}")
        return False