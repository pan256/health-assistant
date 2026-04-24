import api from './index'

// 发送消息（非流式）
export function sendMessage(content, sessionId) {
  return api.post('/chat/message', { content, session_id: sessionId })
}

// 发送消息（流式）- 增加缓冲让输出更流畅
export function sendMessageStream(content, sessionId, onChunk, onDone, onError) {
  const token = localStorage.getItem('token')

  fetch('/api/chat/stream', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    },
    body: JSON.stringify({ content, session_id: sessionId })
  })
    .then(response => {
      if (!response.ok) {
        throw new Error('请求失败')
      }
      return response.body
    })
    .then(body => {
      const reader = body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''
      let lastUpdateTime = Date.now()
      const BUFFER_THRESHOLD = 10  // 累积10个字符（约一个词）
      const TIME_THRESHOLD = 100   // 或100毫秒

      function flushBuffer() {
        if (buffer.length > 0) {
          onChunk(buffer)
          buffer = ''
        }
      }

      function read() {
        reader.read().then(({ done, value }) => {
          if (done) {
            flushBuffer()
            onDone()
            return
          }

          const text = decoder.decode(value)
          const lines = text.split('\n')

          for (const line of lines) {
            if (line.startsWith('data: ')) {
              const data = line.slice(6)
              if (data === '[DONE]') {
                flushBuffer()
                onDone()
                return
              }
              if (data.startsWith('[ERROR]')) {
                onError(data.slice(7))
                return
              }
              // 累积到缓冲区
              buffer += data

              // 检查是否需要刷新
              const now = Date.now()
              if (buffer.length >= BUFFER_THRESHOLD || now - lastUpdateTime >= TIME_THRESHOLD) {
                flushBuffer()
                lastUpdateTime = now
              }
            }
          }

          read()
        })
      }

      read()
    })
    .catch(error => {
      onError(error.message)
    })
}

// 获取会话历史
export function getSessionHistory(sessionId) {
  return api.get(`/chat/history/${sessionId}`)
}

// 获取所有会话
export function getAllSessions() {
  return api.get('/chat/sessions')
}

// 创建新会话
export function createNewSession() {
  return api.post('/chat/session')
}

// 删除会话
export function deleteSession(sessionId) {
  return api.delete(`/chat/session/${sessionId}`)
}

// 清空会话历史
export function clearSessionHistory(sessionId) {
  return api.delete(`/chat/history/${sessionId}`)
}