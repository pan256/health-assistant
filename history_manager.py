"""
聊天历史管理器
按用户存储和管理聊天历史
"""
import json
import os
from datetime import datetime
from core.config import CHAT_HISTORY_DIR


def ensure_history_dir():
    """确保历史目录存在"""
    os.makedirs(CHAT_HISTORY_DIR, exist_ok=True)


class ChatHistoryManager:
    """聊天历史管理类"""

    def __init__(self, user_id: str):
        self.user_id = user_id
        ensure_history_dir()
        self.history_file = os.path.join(CHAT_HISTORY_DIR, f"{user_id}_history.json")
        self._ensure_history_file()

    def _ensure_history_file(self):
        """确保历史文件存在"""
        ensure_history_dir()
        if not os.path.exists(self.history_file):
            self._save_history([])

    def _load_history(self) -> list:
        """加载聊天历史"""
        try:
            with open(self.history_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def _save_history(self, history: list):
        """保存聊天历史"""
        ensure_history_dir()
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存历史失败: {e}")

    def add_message(self, role: str, content: str, session_id: str = None):
        """添加一条消息到历史记录"""
        history = self._load_history()

        if session_id is None:
            session_id = self._get_current_session_id(history)

        message = {
            'role': role,
            'content': content,
            'timestamp': datetime.now().isoformat(),
            'session_id': session_id
        }

        history.append(message)
        self._save_history(history)

    def _get_current_session_id(self, history: list) -> str:
        """获取当前会话ID"""
        if not history:
            return datetime.now().strftime("%Y%m%d_%H%M%S")

        last_session = history[-1].get('session_id')

        # 检查是否超过1小时需要新会话
        try:
            last_time = datetime.fromisoformat(history[-1]['timestamp'])
            if (datetime.now() - last_time).total_seconds() > 3600:
                return datetime.now().strftime("%Y%m%d_%H%M%S")
        except:
            pass

        return last_session or datetime.now().strftime("%Y%m%d_%H%M%S")

    def get_session_history(self, session_id: str) -> list:
        """获取指定会话的所有消息"""
        history = self._load_history()
        return [msg for msg in history if msg.get('session_id') == session_id]

    def get_all_sessions(self) -> list:
        """获取所有会话列表"""
        history = self._load_history()
        sessions = {}

        for msg in history:
            session_id = msg.get('session_id')
            if not session_id:
                continue

            if session_id not in sessions:
                content_preview = msg['content'][:50] + '...' if len(msg['content']) > 50 else msg['content']
                sessions[session_id] = {
                    'id': session_id,
                    'first_message': content_preview,
                    'timestamp': msg['timestamp'],
                    'message_count': 0
                }
            sessions[session_id]['message_count'] += 1

        return sorted(sessions.values(), key=lambda x: x['timestamp'], reverse=True)

    def get_recent_history(self, limit: int = 10) -> list:
        """获取最近的聊天历史"""
        history = self._load_history()
        return history[-limit:] if len(history) > limit else history

    def clear_history(self):
        """清空所有历史"""
        self._save_history([])

    def clear_session(self, session_id: str):
        """清空指定会话"""
        history = self._load_history()
        history = [msg for msg in history if msg.get('session_id') != session_id]
        self._save_history(history)

    def get_formatted_history_for_rag(self, session_id: str = None, limit: int = 5) -> str:
        """获取格式化的历史记录用于RAG上下文"""
        if session_id:
            messages = self.get_session_history(session_id)
        else:
            messages = self.get_recent_history(limit)

        if not messages:
            return ""

        formatted = []
        for msg in messages[-limit:]:
            role_name = "用户" if msg['role'] == 'user' else "助手"
            formatted.append(f"{role_name}: {msg['content']}")

        return "\n".join(formatted)