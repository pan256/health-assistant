"""
医疗科普RAG系统 - 全局配置
"""
import os

# 项目根目录（core的上层目录）
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 数据目录
DATA_DIR = os.path.join(BASE_DIR, "data")
USERS_DB_PATH = os.path.join(DATA_DIR, "users", "users.db")
CHROMA_DB_PATH = os.path.join(DATA_DIR, "chroma_db")
CHAT_HISTORY_DIR = os.path.join(DATA_DIR, "chat_history")

# 知识库路径
KNOWLEDGE_BASE_PATH = os.path.join(BASE_DIR, "knowledge_base", "medical_data.json")

# 阿里云百炼配置
ALIYUN_API_KEY = os.environ.get("ALIYUN_API_KEY", "sk-ed957a9e7366449dafba848c702eb166")
ALIYUN_LLM_MODEL = "qwen-plus"  # 可选: qwen-turbo, qwen-plus, qwen-max
ALIYUN_EMBEDDING_MODEL = "text-embedding-v2"

# Ollama配置（已弃用，保留作为参考）
# OLLAMA_BASE_URL = "http://localhost:11434"
# OLLAMA_MODEL = "qwen2.5:7b"

# RAG配置
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
TOP_K_RETRIEVAL = 3

# 医生角色提示词
DOCTOR_SYSTEM_PROMPT = """你是医疗科普助手"健康小助手"。

回答规则：
- 用简洁的一句话回答问题
- 不加emoji、不加分隔线、不加换行
- 不诊断，建议就医
- 紧急情况提醒拨打120
- 末尾加"【仅供参考，如有不适，请及时就医】"""

# 确保数据目录存在
def ensure_directories():
    """确保所有必要的目录都存在"""
    users_dir = os.path.dirname(USERS_DB_PATH)
    os.makedirs(users_dir, exist_ok=True)
    os.makedirs(CHROMA_DB_PATH, exist_ok=True)
    os.makedirs(CHAT_HISTORY_DIR, exist_ok=True)

ensure_directories()