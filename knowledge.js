import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import {
  uploadFile,
  uploadMultipleFiles,
  getUserDocuments,
  deleteDocument,
  deleteAllDocuments,
  getSupportedTypes
} from '../api/upload'

export const useKnowledgeStore = defineStore('knowledge', () => {
  // 状态
  const documents = ref([])
  const supportedTypes = ref(['.txt', '.md', '.json', '.pdf'])
  const uploading = ref(false)

  // 计算属性
  const documentCount = computed(() => documents.value.length)

  // 方法
  async function fetchDocuments() {
    try {
      const res = await getUserDocuments()
      documents.value = res.documents
      return res.total
    } catch (error) {
      console.error('获取文档列表失败', error)
      return 0
    }
  }

  async function uploadSingleFile(file, category) {
    uploading.value = true
    try {
      const res = await uploadFile(file, category)
      await fetchDocuments()
      return res
    } finally {
      uploading.value = false
    }
  }

  async function uploadFiles(files, category) {
    uploading.value = true
    try {
      const res = await uploadMultipleFiles(files, category)
      await fetchDocuments()
      return res
    } finally {
      uploading.value = false
    }
  }

  async function removeDocument(docId) {
    await deleteDocument(docId)
    await fetchDocuments()
  }

  async function removeAllDocuments() {
    await deleteAllDocuments()
    documents.value = []
  }

  async function loadSupportedTypes() {
    try {
      const res = await getSupportedTypes()
      supportedTypes.value = res.extensions
      return res
    } catch (error) {
      console.error('获取支持类型失败', error)
      return { extensions: ['.txt', '.md', '.json', '.pdf'], max_size_mb: 10 }
    }
  }

  return {
    documents,
    supportedTypes,
    uploading,
    documentCount,
    fetchDocuments,
    uploadSingleFile,
    uploadFiles,
    removeDocument,
    removeAllDocuments,
    loadSupportedTypes
  }
})