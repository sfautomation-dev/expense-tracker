import { useQuery } from '@tanstack/react-query'
import { getUploadStatus } from '../api/uploads'
import { POLL_INTERVAL } from '../constants'

export const useUploadStatus = (jobId, enabled = true) => {
  return useQuery({
    queryKey: ['uploadJob', jobId],
    queryFn: () => getUploadStatus(jobId),
    enabled: enabled && !!jobId,
    refetchInterval: (data) => {
      if (data?.status === 'done' || data?.status === 'failed') {
        return false
      }
      return POLL_INTERVAL
    },
    staleTime: 0,
  })
}
