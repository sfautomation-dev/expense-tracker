import { useState, useCallback } from 'react'

export const usePagination = (initialSkip = 0, initialLimit = 50) => {
  const [skip, setSkip] = useState(initialSkip)
  const [limit, setLimit] = useState(initialLimit)

  const goToPage = useCallback((pageNumber) => {
    setSkip(pageNumber * limit)
  }, [limit])

  const nextPage = useCallback(() => {
    setSkip(prev => prev + limit)
  }, [limit])

  const prevPage = useCallback(() => {
    setSkip(prev => Math.max(0, prev - limit))
  }, [limit])

  const resetPagination = useCallback(() => {
    setSkip(0)
  }, [])

  return {
    skip,
    limit,
    setSkip,
    setLimit,
    goToPage,
    nextPage,
    prevPage,
    resetPagination,
    currentPage: Math.floor(skip / limit),
  }
}
