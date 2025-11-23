import client from './client'

export const uploadFile = async (file) => {
  const formData = new FormData()
  formData.append('file', file)

  const response = await client.post('/uploads', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  })
  return response.data
}

export const getUploadStatus = async (jobId) => {
  const response = await client.get(`/uploads/${jobId}`)
  return response.data
}
