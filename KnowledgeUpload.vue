<template>
  <div class="knowledge-upload">
    <!-- 上传入口 -->
    <div class="upload-section">
      <div class="section-header">
        <div class="section-icon">📚</div>
        <span class="section-title">知识库</span>
      </div>

      <!-- 知识库状态 -->
      <div class="knowledge-status">
        <div v-if="initialized" class="status-badge success">
          <span class="status-dot"></span>
          已加载 {{ totalCount }} 条知识
        </div>
        <button v-else class="init-btn" :disabled="initLoading" @click="initKnowledge">
          <span v-if="initLoading">加载中...</span>
          <span v-else>初始化知识库</span>
        </button>
      </div>

      <!-- 上传按钮 -->
      <el-upload
        v-if="initialized"
        ref="uploadRef"
        class="upload-area"
        :action="uploadUrl"
        :headers="uploadHeaders"
        :data="{ category: '用户上传' }"
        :accept="acceptTypes"
        :multiple="true"
        :show-file-list="false"
        :before-upload="beforeUpload"
        :on-success="handleSuccess"
        :on-error="handleError"
        :disabled="knowledgeStore.uploading"
      >
        <button class="upload-btn" :disabled="knowledgeStore.uploading">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
            <polyline points="17 8 12 3 7 8"/>
            <line x1="12" y1="3" x2="12" y2="15"/>
          </svg>
          <span v-if="!knowledgeStore.uploading">上传文件</span>
          <span v-else>上传中...</span>
        </button>
      </el-upload>

      <!-- 支持的类型提示 -->
      <div v-if="initialized" class="type-hint">
        支持: TXT, MD, JSON, PDF (最大 10MB)
      </div>

      <!-- 用户文档列表 -->
      <div class="documents-list" v-if="knowledgeStore.documents.length > 0">
        <div class="doc-list-header">
          <span>我的上传</span>
          <span class="doc-count">{{ knowledgeStore.documentCount }}</span>
        </div>
        <div
          v-for="doc in knowledgeStore.documents"
          :key="doc.id"
          class="document-item"
        >
          <div class="doc-icon">{{ getFileIcon(doc.file_type) }}</div>
          <div class="doc-info">
            <div class="doc-name">{{ truncate(doc.source, 20) }}</div>
            <div class="doc-meta">{{ formatDate(doc.upload_time) }}</div>
          </div>
          <button class="delete-btn" @click="handleDelete(doc.id)">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M3 6h18M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>
            </svg>
          </button>
        </div>
      </div>

      <!-- 清空按钮 -->
      <button
        v-if="knowledgeStore.documents.length > 0"
        class="clear-btn"
        @click="handleClearAll"
      >
        清空我的上传
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useKnowledgeStore } from '../stores/knowledge'
import { useUserStore } from '../stores/user'
import { getKnowledgeStatus, initKnowledge as apiInitKnowledge, getDocumentCount } from '../api/knowledge'

const knowledgeStore = useKnowledgeStore()
const userStore = useUserStore()
const uploadRef = ref()

// 知识库初始化状态
const initialized = ref(false)
const initLoading = ref(false)
const totalCount = ref(0)

// 上传配置
const uploadUrl = '/api/upload/upload'
const uploadHeaders = computed(() => ({
  Authorization: `Bearer ${userStore.token}`
}))

// 支持的文件类型
const acceptTypes = computed(() =>
  knowledgeStore.supportedTypes.join(',')
)

// 初始化知识库
async function initKnowledge() {
  initLoading.value = true
  try {
    const res = await apiInitKnowledge()
    if (res.success) {
      ElMessage.success('知识库初始化成功')
      initialized.value = true
      totalCount.value = res.document_count || 0
    } else {
      ElMessage.error(res.message || '初始化失败')
    }
  } catch (error) {
    ElMessage.error('初始化失败，请重试')
  } finally {
    initLoading.value = false
  }
}

// 检查知识库状态
async function checkStatus() {
  try {
    const res = await getKnowledgeStatus()
    initialized.value = res.initialized
    if (res.initialized) {
      const countRes = await getDocumentCount()
      totalCount.value = countRes.count || 0
    }
  } catch (error) {
    console.error('检查知识库状态失败', error)
  }
}

// 上传前验证
function beforeUpload(file) {
  const ext = '.' + file.name.split('.').pop().toLowerCase()
  const isValidType = knowledgeStore.supportedTypes.includes(ext)
  const isLt10M = file.size / 1024 / 1024 < 10

  if (!isValidType) {
    ElMessage.error(`不支持的文件类型: ${ext}`)
    return false
  }
  if (!isLt10M) {
    ElMessage.error('文件大小不能超过 10MB')
    return false
  }

  return true
}

// 上传成功
function handleSuccess(response) {
  if (response.success) {
    ElMessage.success(response.message)
    knowledgeStore.fetchDocuments()
  } else {
    ElMessage.error(response.message || '上传失败')
  }
}

// 上传失败
function handleError(error) {
  ElMessage.error('上传失败，请重试')
}

// 删除文档
async function handleDelete(docId) {
  try {
    await ElMessageBox.confirm('确定删除该文档？', '提示', {
      type: 'warning'
    })
    await knowledgeStore.removeDocument(docId)
    ElMessage.success('文档已删除')
  } catch (e) {
    // 用户取消
  }
}

// 清空所有
async function handleClearAll() {
  try {
    await ElMessageBox.confirm('确定清空所有上传的文档？此操作不可恢复。', '警告', {
      type: 'warning'
    })
    await knowledgeStore.removeAllDocuments()
    ElMessage.success('所有文档已清空')
  } catch (e) {
    // 用户取消
  }
}

// 辅助函数
function getFileIcon(type) {
  const icons = {
    'txt': '📄',
    'md': '📝',
    'json': '📋',
    'pdf': '📕'
  }
  return icons[type] || '📁'
}

function truncate(str, maxLen) {
  if (!str) return ''
  return str.length > maxLen ? str.slice(0, maxLen) + '...' : str
}

function formatDate(dateStr) {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

onMounted(async () => {
  await checkStatus()
  await knowledgeStore.loadSupportedTypes()
  if (initialized.value) {
    await knowledgeStore.fetchDocuments()
  }
})
</script>

<style scoped>
.knowledge-upload {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid rgba(0, 0, 0, 0.08);
}

.section-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.section-icon {
  font-size: 1.2rem;
}

.section-title {
  font-size: 0.9rem;
  color: #666;
}

.knowledge-status {
  margin-bottom: 12px;
}

.status-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 0.85rem;
}

.status-badge.success {
  background: rgba(82, 196, 26, 0.1);
  color: #52c41a;
}

.status-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #52c41a;
}

.init-btn {
  width: 100%;
  padding: 10px 16px;
  border: 1px solid rgba(102, 126, 234, 0.3);
  background: rgba(102, 126, 234, 0.1);
  color: #667eea;
  border-radius: 10px;
  cursor: pointer;
  font-size: 0.85rem;
  transition: all 0.3s ease;
}

.init-btn:hover:not(:disabled) {
  background: rgba(102, 126, 234, 0.2);
}

.init-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.upload-area {
  width: 100%;
}

.upload-btn {
  width: 100%;
  padding: 10px 16px;
  border: 1px solid rgba(102, 126, 234, 0.3);
  background: rgba(102, 126, 234, 0.1);
  color: #667eea;
  border-radius: 10px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  font-size: 0.85rem;
  transition: all 0.3s ease;
}

.upload-btn:hover:not(:disabled) {
  background: rgba(102, 126, 234, 0.2);
}

.upload-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.upload-btn svg {
  width: 16px;
  height: 16px;
}

.type-hint {
  text-align: center;
  color: #999;
  font-size: 0.75rem;
  margin-top: 8px;
}

.documents-list {
  margin-top: 12px;
  max-height: 150px;
  overflow-y: auto;
}

.doc-list-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 6px 0;
  font-size: 0.8rem;
  color: #999;
}

.doc-count {
  background: rgba(102, 126, 234, 0.15);
  color: #667eea;
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 0.75rem;
}

.document-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 12px;
  background: rgba(255, 255, 255, 0.6);
  border-radius: 8px;
  margin-bottom: 6px;
  border: 1px solid rgba(0, 0, 0, 0.05);
}

.doc-icon {
  font-size: 1.2rem;
}

.doc-info {
  flex: 1;
  min-width: 0;
}

.doc-name {
  font-size: 0.8rem;
  color: #333;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.doc-meta {
  font-size: 0.7rem;
  color: #999;
  margin-top: 2px;
}

.delete-btn {
  padding: 4px;
  border: none;
  background: transparent;
  color: #999;
  cursor: pointer;
  transition: color 0.2s;
}

.delete-btn:hover {
  color: #ff4d4d;
}

.delete-btn svg {
  width: 14px;
  height: 14px;
}

.clear-btn {
  width: 100%;
  padding: 6px;
  margin-top: 8px;
  border: 1px solid rgba(255, 77, 77, 0.2);
  background: transparent;
  color: rgba(255, 77, 77, 0.8);
  border-radius: 8px;
  cursor: pointer;
  font-size: 0.75rem;
  transition: all 0.2s;
}

.clear-btn:hover {
  background: rgba(255, 77, 77, 0.1);
  color: #ff4d4d;
}
</style>