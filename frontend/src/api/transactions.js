import client from './client'

export const getTransactions = async (params) => {
  const response = await client.get('/transactions', { params })
  return response.data
}

export const getTransaction = async (id) => {
  const response = await client.get(`/transactions/${id}`)
  return response.data
}

export const overrideTransactionCategory = async (id, data) => {
  const response = await client.post(`/transactions/${id}/override`, data)
  return response.data
}
