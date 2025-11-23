import { useRef } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { ArrowUpTrayIcon } from '@heroicons/react/24/outline'
import { Button } from '../../components/ui/Button'
import { fileSchema } from '../../utils/validators'
import { showError } from '../../utils/toasts'

export const UploadForm = ({ onUpload, isLoading }) => {
  const { register, handleSubmit, formState: { errors }, reset } = useForm({
    resolver: zodResolver(fileSchema),
  })
  const fileInputRef = useRef(null)

  const onSubmit = async (data) => {
    try {
      await onUpload(data.file)
      reset()
    } catch (error) {
      showError(error.message || 'Upload failed')
    }
  }

  const handleDragOver = (e) => {
    e.preventDefault()
    e.stopPropagation()
  }

  const handleDrop = (e) => {
    e.preventDefault()
    e.stopPropagation()
    const file = e.dataTransfer.files[0]
    if (file) {
      fileInputRef.current.files = e.dataTransfer.files
      handleSubmit(onSubmit)()
    }
  }

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
      <div
        onDragOver={handleDragOver}
        onDrop={handleDrop}
        className="border-2 border-dashed border-gray-300 rounded-lg p-12 text-center hover:border-blue-500 transition-colors cursor-pointer"
        onClick={() => fileInputRef.current?.click()}
        role="presentation"
      >
        <ArrowUpTrayIcon className="w-12 h-12 text-gray-400 mx-auto mb-2" />
        <p className="text-gray-700 font-medium">
          Drag and drop your CSV file here
        </p>
        <p className="text-gray-500 text-sm mt-1">
          or click to browse
        </p>
        <p className="text-gray-400 text-xs mt-2">
          Max file size: 50MB
        </p>
      </div>

      <input
        ref={fileInputRef}
        type="file"
        accept=".csv"
        {...register('file')}
        className="hidden"
      />

      {errors.file && (
        <p className="text-red-600 text-sm">{errors.file.message}</p>
      )}

      <Button
        type="submit"
        loading={isLoading}
        className="w-full"
      >
        Upload CSV
      </Button>

      <div className="mt-4 p-4 bg-blue-50 rounded-lg">
        <p className="text-sm text-blue-900">
          💡 Need a sample? Download a{' '}
          <a
            href="/sample_data/invoices_sample.csv"
            download
            className="font-semibold text-blue-600 hover:text-blue-800 underline"
          >
            sample CSV
          </a>
        </p>
      </div>
    </form>
  )
}
