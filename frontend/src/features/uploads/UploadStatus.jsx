import { CheckCircleIcon, ExclamationCircleIcon } from '@heroicons/react/24/outline'
import { Spinner } from '../../components/ui/Spinner'
import { formatDateTime } from '../../utils/formatters'

export const UploadStatus = ({ job, isLoading, error }) => {
  if (isLoading) {
    return (
      <div className="flex justify-center items-center h-40">
        <Spinner size="lg" />
      </div>
    )
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-6">
        <div className="flex items-start">
          <ExclamationCircleIcon className="w-6 h-6 text-red-600 mr-4 flex-shrink-0 mt-0.5" />
          <div>
            <h3 className="font-semibold text-red-900">Upload failed</h3>
            <p className="text-red-700 mt-1">{error}</p>
          </div>
        </div>
      </div>
    )
  }

  if (!job) return null

  const isComplete = job.status === 'done' || job.status === 'failed'

  return (
    <div className="bg-white border border-gray-200 rounded-lg p-6 space-y-6">
      <div>
        <div className="flex items-center justify-between mb-2">
          <h3 className="font-semibold text-gray-900">
            {job.filename}
          </h3>
          {job.status === 'done' && (
            <CheckCircleIcon className="w-6 h-6 text-green-600" />
          )}
          {job.status === 'processing' && (
            <Spinner size="sm" className="text-blue-600" />
          )}
          {job.status === 'failed' && (
            <ExclamationCircleIcon className="w-6 h-6 text-red-600" />
          )}
        </div>
        <p className="text-sm text-gray-600">
          Status: <span className="font-semibold">{job.status}</span>
        </p>
      </div>

      <div className="grid grid-cols-3 gap-4">
        <div className="bg-gray-50 rounded p-3">
          <p className="text-xs text-gray-600">Processed</p>
          <p className="text-2xl font-bold text-gray-900">{job.records_processed}</p>
        </div>
        <div className="bg-gray-50 rounded p-3">
          <p className="text-xs text-gray-600">Failed</p>
          <p className="text-2xl font-bold text-red-600">{job.records_failed}</p>
        </div>
        <div className="bg-gray-50 rounded p-3">
          <p className="text-xs text-gray-600">Total</p>
          <p className="text-2xl font-bold text-gray-900">
            {job.records_processed + job.records_failed}
          </p>
        </div>
      </div>

      {job.error_message && (
        <div className="bg-red-50 border border-red-200 rounded p-3">
          <p className="text-sm text-red-700">{job.error_message}</p>
        </div>
      )}

      <div className="text-xs text-gray-500 space-y-1">
        {job.created_at && (
          <p>Created: {formatDateTime(job.created_at)}</p>
        )}
        {job.started_at && (
          <p>Started: {formatDateTime(job.started_at)}</p>
        )}
        {job.completed_at && (
          <p>Completed: {formatDateTime(job.completed_at)}</p>
        )}
      </div>

      {isComplete && (
        <div className="text-center pt-4 border-t">
          <p className="text-sm text-gray-700">
            {job.status === 'done'
              ? '✓ Upload complete! Check the Transactions page to view your data.'
              : '✗ Upload failed. Please try again.'}
          </p>
        </div>
      )}
    </div>
  )
}
