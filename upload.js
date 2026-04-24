import api from './index'

// 上传单个文件
export function uploadFile(file, category = '用户上传') {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('category', category)

  return api.post('/upload/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

// 批量上传文件
export function uploadMultipleFiles(files, category = '用户上传') {
  const formData = new FormData()
  files.forEach(file => {
    formData.append('files', file)
  })
  formData.append('category', category)

  return api.post('/upload/upload-multiple', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

// 获取用户上传的文档列表
export function getUserDocuments() {
  return api.get('/upload/documents')
}

// 删除单个文档
export function deleteDocument(docId) {
  return api.delete(`/upload/documents/${docId}`)
}

// 删除所有用户文档
export function deleteAllDocuments() {
  return api.delete('/upload/documents')
}

// 获取支持的文件类型
export function getSupportedTypes() {
  return api.get('/upload/supported-types')
}