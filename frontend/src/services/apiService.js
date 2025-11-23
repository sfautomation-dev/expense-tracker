import client from '../api/client'

export const apiService = {
  client,
  
  isHealthy: async () => {
    try {
      const response = await client.get('/health', { timeout: 5000 })
      return response.status === 200
    } catch {
      return false
    }
  },
}
