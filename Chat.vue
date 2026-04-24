<template>
  <div class="chat-wrapper">
    <!-- 新对话确认弹窗 -->
    <el-dialog
      v-model="showNewDialog"
      title="开始对话"
      width="400"
      :close-on-click-modal="false"
      :close-on-press-escape="false"
    >
      <div class="dialog-content">
        <div class="dialog-icon">💬</div>
        <p>您有历史对话记录，是否开启新的对话？</p>
      </div>
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="continueHistory">继续上次对话</el-button>
          <el-button type="primary" @click="startNewChat">开启新对话</el-button>
        </div>
      </template>
    </el-dialog>

    <!-- 侧边栏 -->
    <aside class="sidebar">
      <div class="sidebar-header">
        <div class="user-avatar">
          <div class="avatar-ring"></div>
          <span class="avatar-text">{{ userStore.username?.charAt(0) || 'U' }}</span>
        </div>
        <div class="user-info">
          <span class="user-name">{{ userStore.username }}</span>
          <span class="user-status">在线</span>
        </div>
      </div>

      <!-- 新对话按钮 -->
      <div class="sidebar-actions">
        <button class="action-btn new-chat-btn" @click="startNewChat">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M12 5v14M5 12h14"/>
          </svg>
          <span>新对话</span>
        </button>
      </div>

      <!-- 历史对话列表 -->
      <div class="sessions-section">
        <div class="section-title">
          <span>历史对话</span>
          <span class="session-count">{{ sessions.length }}</span>
        </div>
        <div class="sessions-list">
          <div
            v-for="session in sessions"
            :key="session.id"
            :class="['session-item', { active: session.id === chatStore.currentSessionId }]"
            @click="loadSession(session.id)"
          >
            <div class="session-icon">💬</div>
            <div class="session-content">
              <div class="session-preview">{{ session.preview }}</div>
              <div class="session-meta">{{ session.time }}</div>
            </div>
          </div>
          <div v-if="sessions.length === 0" class="empty-state">
            <span>暂无历史对话</span>
          </div>
        </div>
      </div>

      <!-- 知识库上传入口 -->
      <KnowledgeUpload />

      <div class="sidebar-footer">
        <button class="logout-btn" @click="handleLogout">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/>
            <polyline points="16 17 21 12 16 7"/>
            <line x1="21" y1="12" x2="9" y2="12"/>
          </svg>
          <span>退出登录</span>
        </button>
      </div>
    </aside>

    <!-- 主聊天区域 -->
    <main class="chat-main">
      <!-- 头部 -->
      <header class="chat-header">
        <div class="header-content">
          <div class="assistant-info">
            <div class="assistant-avatar">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M22 12h-4l-3 9L9 3l-3 9H2"/>
              </svg>
            </div>
            <div class="assistant-details">
              <h1>健康科普助手</h1>
              <p>AI 驱动的医疗知识问答</p>
            </div>
          </div>
        </div>
      </header>

      <!-- 温馨提示 -->
      <div class="warning-banner">
        <div class="warning-icon">⚠️</div>
        <span>本系统仅提供健康科普知识，不能替代专业医疗诊断。如有不适，请及时就医。</span>
      </div>

      <!-- 消息区域 -->
      <div class="messages-container" ref="messageListRef">
        <!-- 欢迎消息 -->
        <div v-if="chatStore.messages.length === 0" class="welcome-section">
          <div class="welcome-card">
            <div class="welcome-icon">👋</div>
            <h2>欢迎使用健康科普助手</h2>
            <p>我可以帮助你了解以下内容：</p>
            <div class="feature-grid">
              <div class="feature-item" @click="quickAsk('常见感冒应该如何预防和治疗？')">
                <div class="feature-icon">🔬</div>
                <span>疾病科普知识</span>
              </div>
              <div class="feature-item" @click="quickAsk('健康的生活方式有哪些？')">
                <div class="feature-icon">🏃</div>
                <span>健康生活方式</span>
              </div>
              <div class="feature-item" @click="quickAsk('日常用药需要注意什么？')">
                <div class="feature-icon">💊</div>
                <span>用药常识提醒</span>
              </div>
              <div class="feature-item" @click="quickAsk('遇到紧急情况如何自救？')">
                <div class="feature-icon">🚑</div>
                <span>急救基础知识</span>
              </div>
            </div>
            <p class="welcome-tip">请输入您想了解的健康话题，开始对话吧！</p>
          </div>
        </div>

        <!-- 消息列表 -->
        <div
          v-for="(msg, index) in chatStore.messages"
          :key="index"
          :class="['message', msg.role]"
        >
          <div class="message-avatar">
            <span v-if="msg.role === 'user'">{{ userStore.username?.charAt(0) || 'U' }}</span>
            <svg v-else viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M22 12h-4l-3 9L9 3l-3 9H2"/>
            </svg>
          </div>
          <div class="message-content">
            <div class="message-role" v-if="msg.role === 'user'">{{ msg.role === 'user' ? '你' : '' }}</div>
            <div class="message-text">{{ msg.content }}</div>
          </div>
        </div>
      </div>

      <!-- 输入区域 -->
      <div class="input-section">
        <div class="input-container">
          <textarea
            v-model="inputMessage"
            placeholder="请输入您想了解的健康话题..."
            @keydown.enter.exact.prevent="sendMessage"
            rows="1"
            class="message-input"
            ref="inputRef"
          ></textarea>
          <button
            class="send-btn"
            :disabled="!inputMessage.trim() || sending"
            @click="sendMessage"
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="22" y1="2" x2="11" y2="13"/>
              <polygon points="22 2 15 22 11 13 2 9 22 2"/>
            </svg>
          </button>
        </div>
        <div class="input-hint">
          <span>Enter 发送 | Shift+Enter 换行</span>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '../stores/user'
import { useChatStore } from '../stores/chat'
import { sendMessageStream, getSessionHistory, createNewSession, getAllSessions } from '../api/chat'
import KnowledgeUpload from '../components/KnowledgeUpload.vue'

const router = useRouter()
const userStore = useUserStore()
const chatStore = useChatStore()

const inputMessage = ref('')
const sending = ref(false)
const messageListRef = ref()
const inputRef = ref()
const showNewDialog = ref(false)
const sessions = ref([])

// 快捷提问
function quickAsk(question) {
  inputMessage.value = question
  sendMessage()
}

async function sendMessage() {
  if (!inputMessage.value.trim() || sending.value) return

  // 如果没有 sessionId，先创建一个
  if (!chatStore.currentSessionId) {
    const res = await createNewSession()
    chatStore.currentSessionId = res.session_id
  }

  const content = inputMessage.value.trim()
  inputMessage.value = ''
  sending.value = true

  // 添加用户消息
  chatStore.addMessage({ role: 'user', content, timestamp: new Date().toISOString() })
  scrollToBottom()

  // 添加一个空的助手消息用于流式填充
  const assistantMessage = { role: 'assistant', content: '', timestamp: new Date().toISOString() }
  chatStore.addMessage(assistantMessage)
  scrollToBottom()

  // 使用流式 API
  sendMessageStream(
    content,
    chatStore.currentSessionId,
    // onChunk - 收到每个片段（累积后更新）
    (chunk) => {
      assistantMessage.content += chunk
      scrollToBottom()
    },
    // onDone - 完成
    () => {
      sending.value = false
      loadSessions()
    },
    // onError - 错误
    (error) => {
      sending.value = false
      // 移除失败的助手消息
      chatStore.messages.pop()
      ElMessage.error(error || '发送失败')
    }
  )
}

// 加载会话列表
async function loadSessions() {
  try {
    const res = await getAllSessions()
    sessions.value = res.map(s => ({
      id: s.id,
      preview: s.first_message || '新对话',
      time: formatDate(s.timestamp),
      messageCount: s.message_count
    }))
  } catch (error) {
    console.error('加载会话列表失败', error)
  }
}

// 加载指定会话
async function loadSession(sessionId) {
  try {
    const messages = await getSessionHistory(sessionId)
    chatStore.setSession({ id: sessionId, messages })
    chatStore.currentSessionId = sessionId
    scrollToBottom()
  } catch (error) {
    ElMessage.error('加载会话失败')
  }
}

// 继续上次对话
async function continueHistory() {
  showNewDialog.value = false
  if (sessions.value.length > 0) {
    const latestSession = sessions.value[0]
    await loadSession(latestSession.id)
  }
}

// 开启新对话
async function startNewChat() {
  showNewDialog.value = false
  chatStore.clearMessages()
  const res = await createNewSession()
  chatStore.currentSessionId = res.session_id
  sessions.value.unshift({
    id: res.session_id,
    preview: '新对话',
    time: '刚刚',
    messageCount: 0
  })
}

// 格式化日期
function formatDate(dateStr) {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  const now = new Date()
  const diff = now - date
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))

  if (days === 0) {
    const hours = Math.floor(diff / (1000 * 60 * 60))
    if (hours === 0) {
      const minutes = Math.floor(diff / (1000 * 60))
      return minutes <= 1 ? '刚刚' : `${minutes}分钟前`
    }
    return `${hours}小时前`
  } else if (days === 1) {
    return '昨天'
  } else if (days < 7) {
    return `${days}天前`
  } else {
    return date.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric' })
  }
}

function handleLogout() {
  userStore.logout()
  router.push('/login')
}

function scrollToBottom() {
  nextTick(() => {
    if (messageListRef.value) {
      messageListRef.value.scrollTop = messageListRef.value.scrollHeight
    }
  })
}

onMounted(async () => {
  if (!userStore.isLoggedIn) {
    router.push('/login')
    return
  }

  await loadSessions()

  // 如果有历史会话，弹出询问框
  if (sessions.value.length > 0) {
    showNewDialog.value = true
  } else {
    // 没有历史，直接创建新会话
    const res = await createNewSession()
    chatStore.currentSessionId = res.session_id
  }
})
</script>

<style scoped>
.chat-wrapper {
  display: flex;
  height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%);
  color: #333;
  font-family: 'Segoe UI', system-ui, sans-serif;
}

/* 弹窗样式 */
.dialog-content {
  text-align: center;
  padding: 20px 0;
}

.dialog-icon {
  font-size: 3rem;
  margin-bottom: 15px;
}

.dialog-content p {
  color: rgba(0, 0, 0, 0.6);
  margin: 0;
}

.dialog-footer {
  display: flex;
  justify-content: center;
  gap: 10px;
}

/* 侧边栏 */
.sidebar {
  width: 280px;
  background: linear-gradient(180deg, #f8fafc 0%, #eef2f7 100%);
  border-right: 1px solid rgba(0, 0, 0, 0.08);
  display: flex;
  flex-direction: column;
  padding: 20px;
}

.sidebar-header {
  display: flex;
  align-items: center;
  gap: 15px;
  padding-bottom: 20px;
  border-bottom: 1px solid rgba(0, 0, 0, 0.08);
}

.user-avatar {
  width: 50px;
  height: 50px;
  border-radius: 15px;
  background: linear-gradient(135deg, #667eea, #764ba2);
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}

.avatar-ring {
  position: absolute;
  inset: -3px;
  border: 2px solid rgba(102, 126, 234, 0.3);
  border-radius: 18px;
}

.avatar-text {
  font-size: 20px;
  font-weight: 700;
  color: white;
}

.user-info {
  display: flex;
  flex-direction: column;
}

.user-name {
  font-weight: 600;
  font-size: 1rem;
  color: #333;
}

.user-status {
  font-size: 0.8rem;
  color: #52c41a;
}

/* 新对话按钮 */
.sidebar-actions {
  padding: 15px 0;
}

.action-btn {
  width: 100%;
  padding: 12px 16px;
  border: none;
  border-radius: 12px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 10px;
  transition: all 0.3s ease;
}

.new-chat-btn {
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: white;
  font-weight: 600;
}

.new-chat-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 20px rgba(102, 126, 234, 0.3);
}

.new-chat-btn svg {
  width: 20px;
  height: 20px;
}

/* 历史对话列表 */
.sessions-section {
  flex: 1;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  margin-top: 10px;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 0;
  color: #666;
  font-size: 0.85rem;
}

.session-count {
  background: rgba(102, 126, 234, 0.15);
  color: #667eea;
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 0.75rem;
}

.sessions-list {
  flex: 1;
  overflow-y: auto;
  max-height: 200px;
}

.session-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 12px;
  margin-bottom: 6px;
  border-radius: 10px;
  cursor: pointer;
  background: rgba(255, 255, 255, 0.6);
  border: 1px solid rgba(0, 0, 0, 0.05);
  transition: all 0.3s ease;
}

.session-item:hover {
  background: rgba(255, 255, 255, 0.9);
  border-color: rgba(102, 126, 234, 0.2);
}

.session-item.active {
  background: rgba(102, 126, 234, 0.15);
  border-color: rgba(102, 126, 234, 0.3);
}

.session-icon {
  font-size: 1.2rem;
}

.session-content {
  flex: 1;
  min-width: 0;
}

.session-preview {
  font-size: 0.85rem;
  color: #333;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.session-meta {
  font-size: 0.75rem;
  color: #999;
  margin-top: 2px;
}

.empty-state {
  text-align: center;
  padding: 20px;
  color: #999;
  font-size: 0.85rem;
}

.sidebar-footer {
  padding-top: 20px;
  border-top: 1px solid rgba(0, 0, 0, 0.08);
}

.logout-btn {
  width: 100%;
  padding: 10px;
  border: 1px solid rgba(0, 0, 0, 0.1);
  background: transparent;
  color: #666;
  border-radius: 10px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  font-size: 0.85rem;
  transition: all 0.3s ease;
}

.logout-btn:hover {
  background: rgba(255, 77, 77, 0.1);
  border-color: rgba(255, 77, 77, 0.3);
  color: #ff4d4d;
}

.logout-btn svg {
  width: 16px;
  height: 16px;
}

/* 主聊天区域 */
.chat-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #f8fafc;
}

.chat-header {
  padding: 20px 30px;
  background: linear-gradient(180deg, #ffffff 0%, transparent 100%);
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.assistant-info {
  display: flex;
  align-items: center;
  gap: 15px;
}

.assistant-avatar {
  width: 45px;
  height: 45px;
  border-radius: 12px;
  background: linear-gradient(135deg, #667eea, #764ba2);
  display: flex;
  align-items: center;
  justify-content: center;
}

.assistant-avatar svg {
  width: 24px;
  height: 24px;
  color: white;
}

.assistant-details h1 {
  font-size: 1.3rem;
  font-weight: 600;
  margin: 0;
  color: #333;
}

.assistant-details p {
  font-size: 0.85rem;
  color: #999;
  margin: 3px 0 0;
}

.warning-banner {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 30px;
  background: rgba(250, 173, 20, 0.1);
  border-bottom: 1px solid rgba(250, 173, 20, 0.2);
  color: #d48806;
  font-size: 0.9rem;
}

.warning-icon {
  font-size: 1.2rem;
}

/* 消息区域 */
.messages-container {
  flex: 1;
  overflow-y: auto;
  padding: 30px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.welcome-section {
  display: flex;
  justify-content: center;
  padding: 40px 0;
}

.welcome-card {
  max-width: 500px;
  background: rgba(255, 255, 255, 0.9);
  border: 1px solid rgba(0, 0, 0, 0.08);
  border-radius: 20px;
  padding: 40px;
  text-align: center;
}

.welcome-icon {
  font-size: 3rem;
  margin-bottom: 20px;
}

.welcome-card h2 {
  margin: 0 0 15px;
  font-size: 1.5rem;
}

.welcome-card p {
  color: #666;
  margin-bottom: 20px;
}

.feature-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 15px;
  margin-bottom: 25px;
}

.feature-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 15px;
  background: rgba(102, 126, 234, 0.08);
  border-radius: 12px;
  border: 1px solid rgba(102, 126, 234, 0.15);
  cursor: pointer;
  transition: all 0.3s ease;
}

.feature-item:hover {
  background: rgba(102, 126, 234, 0.15);
  border-color: rgba(102, 126, 234, 0.3);
  transform: translateY(-2px);
}

.feature-icon {
  font-size: 1.5rem;
}

.feature-item span {
  color: #333;
}

.welcome-tip {
  color: #667eea;
  font-size: 0.95rem;
}

.message {
  display: flex;
  gap: 15px;
  max-width: 800px;
  animation: message-in 0.3s ease;
}

@keyframes message-in {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.message.user {
  margin-left: auto;
  flex-direction: row-reverse;
}

.message-avatar {
  width: 40px;
  height: 40px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
}

.message.user .message-avatar {
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: white;
}

.message.assistant .message-avatar {
  background: rgba(102, 126, 234, 0.1);
  border: 1px solid rgba(102, 126, 234, 0.2);
}

.message.assistant .message-avatar svg {
  width: 20px;
  height: 20px;
  color: #667eea;
}

.message-content {
  flex: 1;
  min-width: 0;
}

.message-role {
  font-size: 0.85rem;
  color: #999;
  margin-bottom: 8px;
}

.message.user .message-role {
  text-align: right;
}

.message-text {
  padding: 15px 20px;
  border-radius: 16px;
  line-height: 1.6;
}

.message.user .message-text {
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: white;
  border-radius: 16px 16px 4px 16px;
}

.message.assistant .message-text {
  background: rgba(255, 255, 255, 0.9);
  border: 1px solid rgba(0, 0, 0, 0.08);
  color: #333;
  border-radius: 16px 16px 16px 4px;
}

.message-text.typing {
  display: flex;
  gap: 6px;
  padding: 20px;
}

.typing-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #667eea;
  animation: typing-bounce 1.4s infinite ease-in-out;
}

.typing-dot:nth-child(1) { animation-delay: 0s; }
.typing-dot:nth-child(2) { animation-delay: 0.2s; }
.typing-dot:nth-child(3) { animation-delay: 0.4s; }

@keyframes typing-bounce {
  0%, 80%, 100% { transform: translateY(0); }
  40% { transform: translateY(-8px); }
}

/* 输入区域 */
.input-section {
  padding: 20px 30px;
  background: linear-gradient(0deg, #ffffff 0%, transparent 100%);
}

.input-container {
  display: flex;
  gap: 15px;
  max-width: 800px;
  margin: 0 auto;
  background: rgba(255, 255, 255, 0.9);
  border: 1px solid rgba(0, 0, 0, 0.1);
  border-radius: 16px;
  padding: 10px 15px;
}

.input-container:focus-within {
  border-color: rgba(102, 126, 234, 0.3);
  box-shadow: 0 0 20px rgba(102, 126, 234, 0.1);
}

.message-input {
  flex: 1;
  border: none;
  background: transparent;
  color: #333;
  font-size: 1rem;
  resize: none;
  outline: none;
  min-height: 40px;
  max-height: 120px;
}

.message-input::placeholder {
  color: #999;
}

.send-btn {
  width: 45px;
  height: 45px;
  border: none;
  background: linear-gradient(135deg, #667eea, #764ba2);
  border-radius: 12px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.send-btn:hover:not(:disabled) {
  transform: scale(1.05);
  box-shadow: 0 5px 20px rgba(102, 126, 234, 0.3);
}

.send-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.send-btn svg {
  width: 20px;
  height: 20px;
  color: white;
}

.input-hint {
  text-align: center;
  color: #999;
  font-size: 0.8rem;
  margin-top: 10px;
}

/* 滚动条样式 */
::-webkit-scrollbar {
  width: 6px;
}

::-webkit-scrollbar-track {
  background: transparent;
}

::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.2);
  border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
  background: rgba(255, 255, 255, 0.3);
}
</style>