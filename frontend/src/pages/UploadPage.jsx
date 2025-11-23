import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { PageContainer } from '../components/layout/PageContainer'
import { UploadForm } from '../features/uploads/UploadForm'
import { UploadStatus } from '../features/uploads/UploadStatus'
import { uploadFile } from '../api/uploads'
import { showSuccess, showError } from '../utils/toasts'

export default function UploadPage() {
  const [jobId, setJobId] = useState(null)

  const uploadMutation = useMutation({
    mutationFn: uploadFile,
    onSuccess: (data) => {
      setJobId(data.job_id)
      showSuccess('File uploaded! Processing in background...')
    },
    onError: (error) => {
      const message = error.response?.data?.detail || error.message || 'Upload failed'
      showError(message)
    },
  })

  return (
    <PageContainer
      title="Upload CSV"
      subtitle="Import your expense data from a CSV file"
    >
      <div className="max-w-2xl mx-auto">
        {!jobId ? (
          <UploadForm
            onUpload={(file) => uploadMutation.mutate(file)}
            isLoading={uploadMutation.isPending}
          />
        ) : (
          <div className="space-y-6">
            <UploadStatus jobId={jobId} />
            <button
              onClick={() => setJobId(null)}
              className="text-blue-600 hover:text-blue-800 text-sm font-medium"
            >
              ← Upload another file
            </button>
          </div>
        )}
      </div>
    </PageContainer>
  )
}
