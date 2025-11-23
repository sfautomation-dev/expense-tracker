import { useQuery } from '@tanstack/react-query'
import { getTransactions, getTransaction } from '../api/transactions'
import { STALE_TIME, CACHE_TIME } from '../constants'

export const useTransactions = (params) => {
  return useQuery({
    queryKey: ['transactions', params],
    queryFn: () => getTransactions(params),
    staleTime: STALE_TIME,
    gcTime: CACHE_TIME,
  })
}

export const useTransaction = (id, enabled = true) => {
  return useQuery({
    queryKey: ['transaction', id],
    queryFn: () => getTransaction(id),
    enabled: enabled && !!id,
    staleTime: STALE_TIME,
    gcTime: CACHE_TIME,
  })
}
