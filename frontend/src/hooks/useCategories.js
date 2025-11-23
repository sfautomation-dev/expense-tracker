import { useQuery } from '@tanstack/react-query'
import { getCategories } from '../api/categories'
import { STALE_TIME, CACHE_TIME } from '../constants'

export const useCategories = () => {
  return useQuery({
    queryKey: ['categories'],
    queryFn: getCategories,
    staleTime: STALE_TIME,
    gcTime: CACHE_TIME,
  })
}
